#!/usr/bin/env python3
"""R2/R3 cross-spec, MOD-01 modularity, hardware-TCB, anti-drift, and R1–R3 DAG checks (ADR-0101)."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any, Callable


RELEASE_ORDER = {"R1": 1, "R2": 2, "R3": 3}
WITHDRAWN_PROFILES = {"windows-cuda", "linux-cuda"}
WITHDRAWN_BACKENDS = {"backend-ggml-cuda"}
WITHDRAWN_DEVICES = {"floor-windows", "floor-android", "floor-linux", "runpod-cuda"}

REQUIRED_MOD01_CRATES = {
    "unpolar-core",
    "unpolar-admission",
    "unpolar-arena",
    "unpolar-tokenizer",
    "unpolar-ggml-runtime",
    "ggml-sys",
    "backend-ggml-cpu",
    "backend-ggml-metal",
    "unpolar-ffi",
}

REQUIRED_MOD01_FORBIDDEN_EDGES = {
    ("unpolar-core", "ggml-sys"),
    ("unpolar-admission", "ggml-sys"),
    ("unpolar-arena", "ggml-sys"),
    ("unpolar-tokenizer", "ggml-sys"),
    ("unpolar-tokenizer", "unpolar-ggml-runtime"),
    ("unpolar-ggml-runtime", "unpolar-tokenizer"),
    ("backend-ggml-cpu", "backend-ggml-metal"),
    ("backend-ggml-metal", "backend-ggml-cpu"),
    ("unpolar-ffi", "ggml-sys"),
}


def _check_modularity_policy(build: dict[str, Any]) -> list[str]:
    """Validate blocking MOD-01 crate DAG isolation rules in engine-build-config.example.yaml."""
    errors: list[str] = []
    mod = build.get("modularity_policy")
    if not isinstance(mod, dict):
        return ["docs/specs/engine-build-config.example.yaml: missing required `modularity_policy` (MOD-01)"]

    if mod.get("gate") != "MOD-01":
        errors.append(
            f"docs/specs/engine-build-config.example.yaml: modularity_policy.gate must be `MOD-01`, got {mod.get('gate')!r}"
        )
    if mod.get("checker_command") != "cargo xtask check-modularity":
        errors.append(
            "docs/specs/engine-build-config.example.yaml: modularity_policy.checker_command must be `cargo xtask check-modularity`"
        )
    if mod.get("enforce_independent_crate_compilation") is not True:
        errors.append(
            "docs/specs/engine-build-config.example.yaml: modularity_policy.enforce_independent_crate_compilation must be true"
        )

    allowed_map = mod.get("allowed_crate_dependencies")
    if not isinstance(allowed_map, dict):
        errors.append("docs/specs/engine-build-config.example.yaml: modularity_policy.allowed_crate_dependencies must be a mapping")
        return errors

    missing_crates = sorted(REQUIRED_MOD01_CRATES - set(allowed_map.keys()))
    if missing_crates:
        errors.append(f"docs/specs/engine-build-config.example.yaml: allowed_crate_dependencies missing {missing_crates}")

    def _is_str_list(value: Any) -> bool:
        return isinstance(value, list) and all(isinstance(item, str) for item in value)

    def _require_str_list(mapping: dict[str, Any], key: str, gate: str) -> set[str]:
        raw = mapping.get(key)
        if not _is_str_list(raw):
            errors.append(
                f"docs/specs/engine-build-config.example.yaml ({gate}): modularity_policy.{key} must be a list of strings, got {raw!r}"
            )
            return set()
        return set(raw)

    forbidden_edges = {
        (pair[0], pair[1])
        for pair in (mod.get("forbidden_cross_crate_edges") or [])
        if isinstance(pair, list) and len(pair) == 2 and isinstance(pair[0], str) and isinstance(pair[1], str)
    }
    for src, dst in sorted(REQUIRED_MOD01_FORBIDDEN_EDGES):
        raw_src_allowed = allowed_map.get(src)
        allowed = set(raw_src_allowed) if _is_str_list(raw_src_allowed) else set()
        if dst in allowed:
            errors.append(
                f"docs/specs/engine-build-config.example.yaml (MOD-01): crate `{src}` must NEVER allow `{dst}`"
            )
        if (src, dst) not in forbidden_edges:
            errors.append(
                f"docs/specs/engine-build-config.example.yaml (MOD-01): forbidden_cross_crate_edges must list `[{src}, {dst}]`"
            )

    dev_only_bins = _require_str_list(mod, "dev_only_binaries", "MOD-01")
    if "unpolar-dev-cli" not in dev_only_bins:
        errors.append(
            "docs/specs/engine-build-config.example.yaml (MOD-01): modularity_policy.dev_only_binaries must include `unpolar-dev-cli`"
        )
    ban_kinds = _require_str_list(mod, "dev_only_binaries_forbidden_dep_kinds", "MOD-01")
    if not {"normal", "dev", "build"}.issubset(ban_kinds):
        errors.append(
            "docs/specs/engine-build-config.example.yaml (MOD-01): dev_only_binaries_forbidden_dep_kinds must include `[normal, dev, build]`"
        )
    forbid_ext_prod = _require_str_list(mod, "forbidden_external_production_crates", "MOD-01")
    if "tokenizers" not in forbid_ext_prod:
        errors.append(
            "docs/specs/engine-build-config.example.yaml (MOD-01): forbidden_external_production_crates must include `tokenizers`"
        )
    forbid_dev_syms = _require_str_list(mod, "forbidden_dev_crate_symbols", "BUILD-01")
    if not {"unpolar_dev_cli", "tokenizers"}.issubset(forbid_dev_syms):
        errors.append(
            "docs/specs/engine-build-config.example.yaml (BUILD-01): forbidden_dev_crate_symbols must include `[unpolar_dev_cli, tokenizers]`"
        )
    dev_only_crates = _require_str_list(mod, "dev_only_crates", "MOD-01")
    dev_deps_map = mod.get("dev_only_crate_dependencies") or {}
    classified_dev_only = dev_only_crates | dev_only_bins
    dev_dep_keys = set(dev_deps_map.keys()) if isinstance(dev_deps_map, dict) else set()
    if dev_dep_keys != classified_dev_only:
        errors.append(
            f"docs/specs/engine-build-config.example.yaml (MOD-01): dev_only_crate_dependencies keys {sorted(dev_dep_keys)} must match dev_only_crates|dev_only_binaries {sorted(classified_dev_only)}"
        )
    all_dev_only_names = classified_dev_only | dev_dep_keys
    prod_dev_overlap = sorted(set(allowed_map.keys()) & all_dev_only_names)
    if prod_dev_overlap:
        errors.append(
            f"docs/specs/engine-build-config.example.yaml (MOD-01): crate(s) {prod_dev_overlap} cannot be declared in both production allowed_crate_dependencies and dev-only registries"
        )
    dev_kind_overlap = sorted(dev_only_crates & dev_only_bins)
    if dev_kind_overlap:
        errors.append(
            f"docs/specs/engine-build-config.example.yaml (MOD-01): crate(s) {dev_kind_overlap} cannot be listed in both dev_only_crates and dev_only_binaries"
        )
    known_workspace_members = set(allowed_map.keys()) | all_dev_only_names
    valid_workspace_dep_targets = known_workspace_members - dev_only_bins
    ext_workspace_overlap = sorted(known_workspace_members & (forbid_ext_prod | {"tokenizers"}))
    if ext_workspace_overlap:
        errors.append(
            f"docs/specs/engine-build-config.example.yaml (MOD-01): external-only crate(s) {ext_workspace_overlap} must NEVER be declared as workspace crates"
        )

    for prod_crate, prod_deps in allowed_map.items():
        if prod_deps is not None and not _is_str_list(prod_deps):
            errors.append(
                f"docs/specs/engine-build-config.example.yaml (MOD-01): production crate `{prod_crate}` dependencies must be a list of crate-name strings, got {prod_deps!r}"
            )
            continue
        prod_dep_set = set(prod_deps or [])
        leaked_dev_bins = sorted(prod_dep_set & dev_only_bins)
        if leaked_dev_bins:
            errors.append(
                f"docs/specs/engine-build-config.example.yaml (MOD-01): production crate `{prod_crate}` must NEVER allow dev-only binary crate(s) {leaked_dev_bins}"
            )
        leaked_dev_crates = sorted(prod_dep_set & (all_dev_only_names - dev_only_bins))
        if leaked_dev_crates:
            errors.append(
                f"docs/specs/engine-build-config.example.yaml (MOD-01): production crate `{prod_crate}` must NEVER allow dev-only crate(s) {leaked_dev_crates} in production dependencies"
            )
        leaked_ext = sorted(prod_dep_set & forbid_ext_prod)
        if leaked_ext:
            errors.append(
                f"docs/specs/engine-build-config.example.yaml (MOD-01): production crate `{prod_crate}` must NEVER allow forbidden external crate(s) {leaked_ext}"
            )
        undeclared = sorted(prod_dep_set - valid_workspace_dep_targets - dev_only_bins - forbid_ext_prod)
        if undeclared:
            errors.append(
                f"docs/specs/engine-build-config.example.yaml (MOD-01): production crate `{prod_crate}` references undeclared workspace crate(s) {undeclared}"
            )
    cli_deps = dev_deps_map.get("unpolar-dev-cli") if isinstance(dev_deps_map, dict) else None
    if not isinstance(cli_deps, dict):
        errors.append(
            "docs/specs/engine-build-config.example.yaml (MOD-01): dev_only_crate_dependencies must declare `unpolar-dev-cli`"
        )
    else:
        expected_cli_default = {"unpolar-core", "unpolar-admission", "unpolar-arena"}
        actual_default = cli_deps.get("default")
        if not _is_str_list(actual_default) or set(actual_default) != expected_cli_default:
            errors.append(
                f"docs/specs/engine-build-config.example.yaml (MOD-01): unpolar-dev-cli.default must be exactly {sorted(expected_cli_default)} (zero ggml-sys/CMake), got {actual_default!r}"
            )
        expected_exact_list_edges = {
            "feature_tokenizer": {"unpolar-tokenizer"},
            "feature_runtime": {"unpolar-tokenizer", "unpolar-ggml-runtime", "backend-ggml-cpu"},
            "feature_metal": {"unpolar-ggml-runtime", "backend-ggml-metal"},
            "feature_debug_tap": {"unpolar-ggml-runtime"},
            "feature_dev_telemetry": {"unpolar-ggml-runtime"},
            "feature_strict_alloc_audit": {"unpolar-core", "unpolar-arena"},
        }
        for edge_key, req_crates in expected_exact_list_edges.items():
            val = cli_deps.get(edge_key)
            if not _is_str_list(val) or set(val) != req_crates:
                errors.append(
                    f"docs/specs/engine-build-config.example.yaml (MOD-01): unpolar-dev-cli.{edge_key} must be exactly {sorted(req_crates)} (list of crate-name strings, no undeclared or oracle crates), got {val!r}"
                )
        actual_audit = cli_deps.get("feature_strict_alloc_audit")
        hf_edge = cli_deps.get("feature_hf_oracle")
        allowed_hf_oracle_external = {"tokenizers"}
        if (
            not isinstance(hf_edge, dict)
            or not _is_str_list(hf_edge.get("workspace"))
            or set(hf_edge.get("workspace") or []) != {"unpolar-tokenizer"}
            or not _is_str_list(hf_edge.get("external_dev_only"))
            or set(hf_edge.get("external_dev_only") or []) != allowed_hf_oracle_external
        ):
            errors.append(
                f"docs/specs/engine-build-config.example.yaml (MOD-01): unpolar-dev-cli.feature_hf_oracle must declare workspace `['unpolar-tokenizer']` and exact external_dev_only {sorted(allowed_hf_oracle_external)}"
            )

        # Validate EVERY declared feature edge across ALL dev_only_crate_dependencies entries for undeclared crates,
        # and scope `external_dev_only` strictly to `unpolar-dev-cli.feature_hf_oracle` with validated string-list types.
        if isinstance(dev_deps_map, dict):
            for dev_crate, dev_cfg in dev_deps_map.items():
                if not isinstance(dev_cfg, dict):
                    errors.append(
                        f"docs/specs/engine-build-config.example.yaml (MOD-01): dev_only_crate_dependencies.{dev_crate} must be a mapping"
                    )
                    continue
                for feat_key, feat_val in dev_cfg.items():
                    if dev_crate == "unpolar-dev-cli" and feat_key == "feature_hf_oracle":
                        if not isinstance(feat_val, dict):
                            errors.append(
                                "docs/specs/engine-build-config.example.yaml (MOD-01): unpolar-dev-cli.feature_hf_oracle must be a mapping with `workspace` and `external_dev_only` lists"
                            )
                            continue
                        extra_keys = sorted(set(feat_val.keys()) - {"workspace", "external_dev_only"})
                        if extra_keys:
                            errors.append(
                                f"docs/specs/engine-build-config.example.yaml (MOD-01): unpolar-dev-cli.feature_hf_oracle has unexpected keys {extra_keys}"
                            )
                        ws_list = feat_val.get("workspace")
                        ext_list = feat_val.get("external_dev_only")
                        if not _is_str_list(ws_list):
                            errors.append(
                                "docs/specs/engine-build-config.example.yaml (MOD-01): unpolar-dev-cli.feature_hf_oracle.workspace must be a list of crate-name strings"
                            )
                        else:
                            bin_targets = sorted(set(ws_list) & dev_only_bins)
                            if bin_targets:
                                errors.append(
                                    f"docs/specs/engine-build-config.example.yaml (MOD-01): unpolar-dev-cli.feature_hf_oracle.workspace cannot depend on dev-only binary crate(s) {bin_targets}"
                                )
                            bad_ws = sorted(set(ws_list) - valid_workspace_dep_targets - dev_only_bins)
                            if bad_ws:
                                errors.append(
                                    f"docs/specs/engine-build-config.example.yaml (MOD-01): unpolar-dev-cli.feature_hf_oracle.workspace references undeclared workspace crate(s) {bad_ws}"
                                )
                        if not _is_str_list(ext_list):
                            errors.append(
                                "docs/specs/engine-build-config.example.yaml (MOD-01): unpolar-dev-cli.feature_hf_oracle.external_dev_only must be a list of crate-name strings"
                            )
                        else:
                            bad_ext = sorted(set(ext_list) - allowed_hf_oracle_external)
                            if bad_ext:
                                errors.append(
                                    f"docs/specs/engine-build-config.example.yaml (MOD-01): unpolar-dev-cli.feature_hf_oracle.external_dev_only contains unapproved external crate(s) {bad_ext}"
                                )
                    elif _is_str_list(feat_val):
                        bin_targets = sorted(set(feat_val) & dev_only_bins)
                        if bin_targets:
                            errors.append(
                                f"docs/specs/engine-build-config.example.yaml (MOD-01): dev_only_crate_dependencies.{dev_crate}.{feat_key} cannot depend on dev-only binary crate(s) {bin_targets}"
                            )
                        bad_targets = sorted(set(feat_val) - valid_workspace_dep_targets - dev_only_bins)
                        if bad_targets:
                            errors.append(
                                f"docs/specs/engine-build-config.example.yaml (MOD-01): dev_only_crate_dependencies.{dev_crate}.{feat_key} references undeclared workspace crate(s) {bad_targets}"
                            )
                    else:
                        errors.append(
                            f"docs/specs/engine-build-config.example.yaml (MOD-01): dev_only_crate_dependencies.{dev_crate}.{feat_key} must be a list of workspace crate-name strings (external_dev_only is allowed ONLY on unpolar-dev-cli.feature_hf_oracle), got {feat_val!r}"
                        )

        # Reject self-loops and dependency cycles across ALL declared workspace + dev-only crate edges.
        full_graph: dict[str, set[str]] = {
            c: ({d for d in (deps or []) if isinstance(d, str)} & known_workspace_members)
            for c, deps in allowed_map.items()
            if isinstance(deps, list) or deps is None
        }
        if isinstance(dev_deps_map, dict):
            for dev_crate, dev_cfg in dev_deps_map.items():
                edges = full_graph.setdefault(dev_crate, set())
                if not isinstance(dev_cfg, dict):
                    continue
                for feat_val in dev_cfg.values():
                    if isinstance(feat_val, list):
                        edges.update({d for d in feat_val if isinstance(d, str)} & known_workspace_members)
                    elif isinstance(feat_val, dict) and isinstance(feat_val.get("workspace"), list):
                        edges.update({d for d in feat_val["workspace"] if isinstance(d, str)} & known_workspace_members)
        visit_state: dict[str, int] = {}
        reported_cycles: set[tuple[str, ...]] = set()

        def _detect_cycles(node: str, path: list[str]) -> None:
            visit_state[node] = 1
            for nxt in sorted(full_graph.get(node) or set()):
                st = visit_state.get(nxt, 0)
                if st == 1:
                    idx = path.index(nxt)
                    cyc = tuple(path[idx:] + [nxt])
                    if cyc not in reported_cycles:
                        reported_cycles.add(cyc)
                        errors.append(
                            f"docs/specs/engine-build-config.example.yaml (MOD-01): dependency cycle detected: {' -> '.join(cyc)}"
                        )
                elif st == 0:
                    _detect_cycles(nxt, path + [nxt])
            visit_state[node] = 2

        for start_node in sorted(full_graph.keys()):
            if visit_state.get(start_node, 0) == 0:
                _detect_cycles(start_node, [start_node])

        # Verify transitive dependency closure (across both allowed_crate_dependencies and dev_only_crate_dependencies)
        # of all pure/tokenizer/audit CLI features never reaches ggml-sys, unpolar-ggml-spi, or undeclared workspace nodes.
        def _transitive_deps(seeds: list[str], *, allow_external: bool = False) -> tuple[set[str], set[str]]:
            seen: set[str] = set()
            unknown: set[str] = set()
            stack = list(seeds)
            while stack:
                cur = stack.pop()
                if cur in seen:
                    continue
                seen.add(cur)
                if cur not in known_workspace_members:
                    if not (allow_external and cur in allowed_hf_oracle_external):
                        unknown.add(cur)
                    continue
                raw_allowed = allowed_map.get(cur)
                next_nodes = [d for d in raw_allowed if isinstance(d, str)] if isinstance(raw_allowed, list) else []
                if isinstance(dev_deps_map, dict) and isinstance(dev_deps_map.get(cur), dict):
                    dev_default = dev_deps_map[cur].get("default")
                    if isinstance(dev_default, list):
                        next_nodes.extend(d for d in dev_default if isinstance(d, str))
                for nxt in next_nodes:
                    if nxt not in seen:
                        stack.append(nxt)
            return seen, unknown

        pure_cli_edges: list[tuple[str, list[str], bool]] = []
        if _is_str_list(actual_default):
            pure_cli_edges.append(("default", actual_default, False))
        if _is_str_list(cli_deps.get("feature_tokenizer")):
            pure_cli_edges.append(("feature_tokenizer", cli_deps["feature_tokenizer"], False))
        if _is_str_list(actual_audit):
            pure_cli_edges.append(("feature_strict_alloc_audit", actual_audit, False))
        if isinstance(hf_edge, dict) and _is_str_list(hf_edge.get("workspace")):
            pure_cli_edges.append(("feature_hf_oracle.workspace", hf_edge["workspace"], False))
        if isinstance(hf_edge, dict) and _is_str_list(hf_edge.get("external_dev_only")):
            pure_cli_edges.append(("feature_hf_oracle.external_dev_only", hf_edge["external_dev_only"], True))
        for edge_name, edge_seeds, allow_ext in pure_cli_edges:
            closure, unknown = _transitive_deps(edge_seeds, allow_external=allow_ext)
            leaked = sorted(closure & {"ggml-sys", "unpolar-ggml-spi"})
            if leaked:
                errors.append(
                    f"docs/specs/engine-build-config.example.yaml (MOD-01): unpolar-dev-cli.{edge_name} transitively reaches forbidden native crate(s) {leaked}"
                )
            if unknown:
                errors.append(
                    f"docs/specs/engine-build-config.example.yaml (MOD-01): unpolar-dev-cli.{edge_name} reaches undeclared crate(s) {sorted(unknown)}"
                )

    for prof_name in ("ios-decision", "macos-decision", "macos-cpu-ref"):
        prof = (build.get("profiles") or {}).get(prof_name) or {}
        cpu_isa = prof.get("cpu_isa") or {}
        if cpu_isa.get("runtime_dispatch") not in ([], None):
            errors.append(
                f"docs/specs/engine-build-config.example.yaml ({prof_name}): Apple Silicon R2 must set `cpu_isa.runtime_dispatch: []`, got {cpu_isa.get('runtime_dispatch')!r}"
            )
    raw_forbidden_rel = (build.get("toolchain") or {}).get("forbidden_release_features")
    if not _is_str_list(raw_forbidden_rel):
        errors.append(
            f"docs/specs/engine-build-config.example.yaml (BUILD-01): toolchain.forbidden_release_features must be a list of strings, got {raw_forbidden_rel!r}"
        )
        forbidden_rel: set[str] = set()
    else:
        forbidden_rel = set(raw_forbidden_rel)
    for req_feat in ("debug-tap", "dev-telemetry", "strict-alloc-audit"):
        if req_feat not in forbidden_rel:
            errors.append(
                f"docs/specs/engine-build-config.example.yaml (BUILD-01): toolchain.forbidden_release_features must include `{req_feat}` (zero dev-only instrumentation or fail-closed alloc audit in shipped release binaries)"
            )
    return errors


def _check_r2_anti_regression_specs(root: Path, load_yaml: Callable[[Path], Any]) -> list[str]:
    """Prevent reintroduction of audited R2 bugs across specs, CI example, and active R2 docs."""
    errors: list[str] = []
    specs_dir = root / "docs" / "specs"

    # 1. supported-tokenizers.example.yaml
    tok_manifest_path = specs_dir / "supported-tokenizers.example.yaml"
    if not tok_manifest_path.exists():
        errors.append("docs/specs/supported-tokenizers.example.yaml: missing closed R2 tokenizer allowlist manifest (TOK-02)")
    else:
        tok_manifest = load_yaml(tok_manifest_path)
        families = {f.get("id"): f for f in (tok_manifest.get("supported_families") or []) if isinstance(f, dict)}
        bpe = families.get("tok-bpe-bytelevel") or {}
        if not {"qwen35", "qwen2"}.issubset(set(bpe.get("pretokenizers") or [])):
            errors.append("docs/specs/supported-tokenizers.example.yaml: tok-bpe-bytelevel must list both `qwen35` and `qwen2`")
        if (bpe.get("tier3_prompt_fit_check") or {}).get("fixture_path") != "contract/prompt-fit-33-7-en-pl.json":
            errors.append("docs/specs/supported-tokenizers.example.yaml: missing `contract/prompt-fit-33-7-en-pl.json` fixture_path")

    # 2. unpolar-ffi-abi.md anti-regression
    abi_path = specs_dir / "unpolar-ffi-abi.md"
    if abi_path.exists():
        abi_txt = abi_path.read_text(encoding="utf-8")
        for req_tok in ("AtomicU8", "UnpolarTokenizerScratch", "UNPOLAR_STATUS_BUFFER_TOO_SMALL", "dev-telemetry", "UNPOLAR_STATUS_INVALID_ARG"):
            if req_tok not in abi_txt:
                errors.append(f"docs/specs/unpolar-ffi-abi.md: missing required ABI hardening `{req_tok}`")
        if "timings_out != NULL" not in abi_txt:
            errors.append("docs/specs/unpolar-ffi-abi.md: missing fail-closed `timings_out != NULL` release rejection rule (dev-telemetry)")
        if "2 * (gdn_slot_bytes + kv_slot_bytes)" in abi_txt:
            errors.append("docs/specs/unpolar-ffi-abi.md: reintroduced doubled KV cache formula `2 * (gdn_slot_bytes + kv_slot_bytes)`")
        if "uint8_t  _pad[5]" in abi_txt or "uint8_t _pad[5]" in abi_txt:
            errors.append("docs/specs/unpolar-ffi-abi.md: UnpolarRuntimeInfo _pad[5] leaves 4 B implicit padding before u64 (use _pad[1])")

    # 3. qwen35-gguf-contract.yaml anti-regression
    qwen_path = specs_dir / "qwen35-gguf-contract.yaml"
    if qwen_path.exists():
        qwen_txt = qwen_path.read_text(encoding="utf-8")
        for req_tok in ("qwen35.full_attention_interval", "GGML_ROPE_TYPE_NEOX", "vbuffer_realloc_count"):
            if req_tok not in qwen_txt:
                errors.append(f"docs/specs/qwen35-gguf-contract.yaml: missing required Qwen3.5 contract field `{req_tok}`")

    # 4. uvocab-v1-format.md anti-regression
    uvocab_path = specs_dir / "uvocab-v1-format.md"
    if uvocab_path.exists():
        uv_txt = uvocab_path.read_text(encoding="utf-8")
        for req_tok in ("body_crc32", "piece_hash_table", "is_control", "from_bytes_header_only"):
            if req_tok not in uv_txt:
                errors.append(f"docs/specs/uvocab-v1-format.md: missing required `.uvocab` v1 field/API `{req_tok}`")

    # 5. inference-ci.example.yml anti-regression
    ci_path = specs_dir / "inference-ci.example.yml"
    if ci_path.exists():
        ci_txt = ci_path.read_text(encoding="utf-8")
        ci_data = load_yaml(ci_path)
        jobs = ci_data.get("jobs") or {}
        if "--package-path DecisionKit" in ci_txt:
            errors.append("docs/specs/inference-ci.example.yml: forbidden `--package-path DecisionKit` (Package.swift is at repo root)")
        if "--device floor-mobile --device floor-mac" in ci_txt:
            errors.append("docs/specs/inference-ci.example.yml: forbidden multi-device `--device` on one device-lock invocation")
        if "cargo xtask check-modularity" not in ci_txt:
            errors.append("docs/specs/inference-ci.example.yml: missing blocking `cargo xtask check-modularity` (MOD-01)")
        if "actions/checkout@11bd7190" in ci_txt:
            errors.append("docs/specs/inference-ci.example.yml: stale v4 actions/checkout SHA (expected pinned v7.0.1)")
        tla_job = jobs.get("linux-tla") or {}
        if tla_job.get("runs-on") != "ubuntu-latest":
            errors.append("docs/specs/inference-ci.example.yml: `linux-tla` (FORM-01) must run on `ubuntu-latest`")
        cls_job = jobs.get("linux-classification-parity") or {}
        cls_steps = cls_job.get("steps") or []
        has_cls_cmd = any(
            isinstance(s, dict) and "cargo xtask verify-classification --mode ci-synthetic" in str(s.get("run") or "")
            for s in cls_steps
        )
        if cls_job.get("runs-on") != "ubuntu-latest" or not has_cls_cmd:
            errors.append(
                "docs/specs/inference-ci.example.yml: `linux-classification-parity` (CLASS-01) must run `cargo xtask verify-classification --mode ci-synthetic` in its steps on `ubuntu-latest`"
            )
        ci_gate = jobs.get("ci-gate") or {}
        ci_gate_needs = set(ci_gate.get("needs") or [])
        ci_gate_runs = "\n".join(str(s.get("run") or "") for s in (ci_gate.get("steps") or []) if isinstance(s, dict))
        if "linux-classification-parity" not in ci_gate_needs or '"linux-classification-parity"' not in ci_gate_runs:
            errors.append(
                "docs/specs/inference-ci.example.yml: `ci-gate` must require `linux-classification-parity` in both `needs` and required_job list (CLASS-01)"
            )

    # 6. Active R2 docs/cards/draft-skills anti-drift scan
    drift_targets = [
        root / "docs" / "07-module-catalog-contracts.md",
        root / "docs" / "20-enforcement.md",
        root / "docs" / "23-feature-maps-and-formal-verification.md",
        root / "docs" / "29-device-performance.md",
        root / "docs" / "36-custom-model-verification-and-import.md",
        root / "docs" / "r2-delivery" / "README.md",
        root / "agents" / "unpolar-inference" / ".agents" / "skills" / "verify-engine-formal" / "SKILL.md",
        root / "agents" / "unpolar-inference" / ".agents" / "skills" / "verify-engine-classification" / "SKILL.md",
        root / "agents" / "unpolar-inference" / ".agents" / "skills" / "verify-engine-arch-sync" / "SKILL.md",
        root / "agents" / "unpolar-inference" / ".agents" / "skills" / "verify-engine-dev" / "SKILL.md",
        root / "agents" / "unpolar-inference" / ".agents" / "skills" / "engine-perf-matrix" / "SKILL.md",
        root / "agents" / "unpolar-inference" / ".agents" / "skills" / "opt-hillclimb" / "SKILL.md",
    ] + [
        p
        for p in sorted((root / "docs" / "r2-delivery" / "tasks").glob("*.md"))
        if any(p.name.startswith(pref) for pref in ("ENG-", "FV-", "CLASS-R2-", "PERF-R2-", "POL-R2-", "CI-R2-", "DEAD-R2-", "ARCH-SYNC-R2-", "OPT-GUARD-R2-", "RULESET-R2-", "DEV-REACH-R2-", "REL-R2-"))
    ]
    drift_patterns = [
        (re.compile(r"contract/hardware-tcb\.yaml"), "stale `contract/hardware-tcb.yaml` (canonical path is `formal/hardware-tcb.yaml`)"),
        (re.compile(r"Option<SessionInner"), "stale `Option<SessionInner>` (canonical pattern is `SessionInner { needs_reset }` without Option)"),
        (re.compile(r"monotonic slope\s*<=\s*0", re.I), "stale `monotonic slope <= 0` (canonical rule is bounded deltas delta(10->200) && delta(100->200))"),
        (re.compile(r"\bsync_commit\b"), "stale git-SHA `sync_commit` (canonical rebase-invariant field is `covered_tree_sha256`)"),
        (re.compile(r"rust_graph_and_bind_us"), "stale `rust_graph_and_bind_us` (canonical key is `phase_timings_us.graph_bind_us`)"),
    ]
    for path in drift_targets:
        if not path.exists():
            continue
        rel = path.relative_to(root)
        txt = path.read_text(encoding="utf-8")
        for pat, desc in drift_patterns:
            if pat.search(txt):
                errors.append(f"{rel}: {desc}")

    return errors


def check_r2_specs(root: Path, load_yaml: Callable[[Path], Any]) -> list[str]:
    """Validate R2 cross-spec invariants (engine-perf-matrix, engine-build-config, hardware-tcb, r2-delivery-contract)."""
    errors: list[str] = []
    specs_dir = root / "docs" / "specs"
    build_path = specs_dir / "engine-build-config.example.yaml"
    matrix_path = specs_dir / "engine-perf-matrix.example.yaml"
    tcb_path = specs_dir / "hardware-tcb.example.yaml"
    r2_contract_path = specs_dir / "r2-delivery-contract.yaml"

    if build_path.exists():
        build = load_yaml(build_path)
        errors.extend(_check_modularity_policy(build))
        profiles = build.get("profiles") or {}
        for bad_prof in sorted(set(profiles.keys()) & WITHDRAWN_PROFILES):
            errors.append(
                f"docs/specs/engine-build-config.example.yaml: withdrawn non-Apple profile `{bad_prof}` must not be declared (ADR-0101)"
            )
        if matrix_path.exists():
            matrix = load_yaml(matrix_path)
            for bad_dev in sorted(set((matrix.get("device_pool") or {}).keys()) & WITHDRAWN_DEVICES):
                errors.append(
                    f"docs/specs/engine-perf-matrix.example.yaml: withdrawn device `{bad_dev}` must not appear in device_pool (ADR-0101)"
                )
            for cfg in matrix.get("configurations") or []:
                cid = cfg.get("id", "<unknown>")
                prof_name = cfg.get("profile")
                backend = cfg.get("backend")
                tok = cfg.get("tokenizer")
                if backend in WITHDRAWN_BACKENDS:
                    errors.append(
                        f"docs/specs/engine-perf-matrix.example.yaml ({cid}): withdrawn backend `{backend}` must not be declared (ADR-0101)"
                    )
                if prof_name not in profiles:
                    errors.append(
                        f"docs/specs/engine-perf-matrix.example.yaml ({cid}): unknown profile `{prof_name}` "
                        "(not in engine-build-config.example.yaml)"
                    )
                    continue
                prof = profiles[prof_name]
                enabled_backends = {
                    b.get("name") for b in (prof.get("backends") or {}).get("enabled") or [] if isinstance(b, dict)
                }
                if backend not in enabled_backends:
                    errors.append(
                        f"docs/specs/engine-perf-matrix.example.yaml ({cid}): backend `{backend}` "
                        f"not in `{prof_name}` enabled backends {sorted(enabled_backends)}"
                    )
                tok_engines = set((prof.get("tokenizers") or {}).get("engines") or [])
                if tok not in tok_engines:
                    errors.append(
                        f"docs/specs/engine-perf-matrix.example.yaml ({cid}): tokenizer `{tok}` "
                        f"not in `{prof_name}` engines {sorted(tok_engines)}"
                    )

    schema_path = specs_dir / "perf-matrix-record.schema.json"
    if matrix_path.exists() and schema_path.exists():
        matrix = load_yaml(matrix_path)
        schema = json.loads(schema_path.read_text(encoding="utf-8"))
        defs = schema.get("$defs") or {}
        metric_props = set((defs.get("metrics") or {}).get("properties") or {})
        phase_props = {f"phase_timings_us.{k}" for k in ((defs.get("phaseTimingsUs") or {}).get("properties") or {})}
        alloc_props = {f"native_alloc_stability.{k}" for k in ((defs.get("nativeAllocStability") or {}).get("properties") or {})}
        opt_props = {f"backend_options.{k}" for k in ((defs.get("backendOptions") or {}).get("properties") or {})}
        allowed_metric_keys = metric_props | phase_props | alloc_props | opt_props
        for mkey in matrix.get("metrics") or []:
            if mkey not in allowed_metric_keys:
                errors.append(
                    f"docs/specs/engine-perf-matrix.example.yaml: metric `{mkey}` "
                    "does not exist in docs/specs/perf-matrix-record.schema.json"
                )

    if tcb_path.exists():
        tcb = load_yaml(tcb_path)
        if tcb.get("canonical_path_in_inference") != "formal/hardware-tcb.yaml":
            errors.append(
                f"docs/specs/hardware-tcb.example.yaml: canonical_path_in_inference must be `formal/hardware-tcb.yaml`, got {tcb.get('canonical_path_in_inference')!r}"
            )
        for prof_name, pdata in (tcb.get("profiles") or {}).items():
            axioms = pdata.get("tcb_axioms_mib") or {}
            total = pdata.get("total_tcb_mib")
            if isinstance(total, (int, float)) and axioms:
                summed = round(sum(float(v.get("max_mib", 0.0)) for v in axioms.values() if isinstance(v, dict)), 2)
                if abs(summed - float(total)) > 0.01:
                    errors.append(
                        f"docs/specs/hardware-tcb.example.yaml ({prof_name}): total_tcb_mib={total} "
                        f"disagrees with sum(tcb_axioms_mib.*.max_mib)={summed}"
                    )
            for key, entry in axioms.items():
                if not isinstance(entry, dict):
                    continue
                if entry.get("measured_mib") is not None:
                    cites = entry.get("cites")
                    if not isinstance(cites, str) or not (root / cites).exists():
                        errors.append(
                            f"docs/specs/hardware-tcb.example.yaml ({prof_name}.{key}): "
                            f"non-null measured_mib cites missing path `{cites}` (BUDGET-03)"
                        )

    if r2_contract_path.exists():
        contract = load_yaml(r2_contract_path)
        entry_prereqs = contract.get("entry_prerequisites") or {}
        if entry_prereqs.get("no_runtime_code_changes") is not True:
            errors.append(
                "docs/specs/r2-delivery-contract.yaml: entry_prerequisites.no_runtime_code_changes must be true (ADR-0101)"
            )
        known_ids: set[str] = set()
        owner_gate_cards: set[str] = set()
        actual_r2_ids: set[str] = set()
        for d in (
            root / "docs" / "r1-delivery" / "tasks",
            root / "docs" / "r2-delivery" / "tasks",
            root / "docs" / "optimization-delivery" / "tasks",
        ):
            if d.is_dir():
                for p in d.glob("*.md"):
                    raw = p.read_text(encoding="utf-8")
                    m = re.search(r"^id:\s*[\"']?([^\"'\n]+)[\"']?", raw, flags=re.M)
                    if m:
                        cid = m.group(1).strip()
                        known_ids.add(cid)
                        if re.search(r"^owner_gate:\s*true\b", raw, flags=re.M):
                            owner_gate_cards.add(cid)
                        m_rel = re.search(r"^release:\s*[\"']?([^\"'\n]+)[\"']?", raw, flags=re.M)
                        m_st = re.search(r"^status:\s*[\"']?([^\"'\n]+)[\"']?", raw, flags=re.M)
                        if (
                            m_rel
                            and m_rel.group(1).strip() == "R2"
                            and (not m_st or m_st.group(1).strip() != "Withdrawn")
                        ):
                            actual_r2_ids.add(cid)
        active_r2_ids: set[str] = set()
        for group, ids in (contract.get("active_r2_cards") or {}).items():
            for cid in ids or []:
                active_r2_ids.add(cid)
                if cid not in known_ids:
                    errors.append(
                        f"docs/specs/r2-delivery-contract.yaml (active_r2_cards.{group}): unknown card `{cid}`"
                    )
        if active_r2_ids != actual_r2_ids:
            errors.append(
                f"docs/specs/r2-delivery-contract.yaml: active_r2_cards {sorted(active_r2_ids)} "
                f"disagrees with non-Withdrawn release: R2 cards {sorted(actual_r2_ids)} (ADR-0101)"
            )
        declared_owner_gates = set(contract.get("owner_gates") or [])
        expected_r2_owner_gates = active_r2_ids & owner_gate_cards
        if declared_owner_gates != expected_r2_owner_gates:
            errors.append(
                f"docs/specs/r2-delivery-contract.yaml: owner_gates {sorted(declared_owner_gates)} "
                f"disagrees with card frontmatter {sorted(expected_r2_owner_gates)}"
            )
        r2_gates_introduced = set((contract.get("r2_gates") or {}).get("introduced_or_promoted") or [])
        enf_path = root / "docs" / "20-enforcement.md"
        if enf_path.exists():
            enf_txt = enf_path.read_text(encoding="utf-8")
            catalog_gates = set(re.findall(r"^\|\s*([A-Z]+(?:-[A-Z]+)*-\d+)\s*\|", enf_txt, flags=re.M))
            for gid in sorted(r2_gates_introduced):
                if gid not in catalog_gates:
                    errors.append(
                        f"docs/specs/r2-delivery-contract.yaml: gate `{gid}` missing from docs/20-enforcement.md"
                    )
        closure_card = (contract.get("exit_criteria") or {}).get("closure_card")
        if closure_card != "R2-02" or closure_card not in active_r2_ids:
            errors.append(
                f"docs/specs/r2-delivery-contract.yaml: exit_criteria.closure_card must be `R2-02` and listed in active_r2_cards (got {closure_card!r})"
            )

    opt_guard_path = specs_dir / "opt-trial-guard.example.yaml"
    if not opt_guard_path.exists():
        errors.append("docs/specs/opt-trial-guard.example.yaml: missing required OPT-GUARD-01 guardrail & Linux host contract (ADR-0094)")
    else:
        og = load_yaml(opt_guard_path)
        if og.get("gate") != "OPT-GUARD-01":
            errors.append(f"docs/specs/opt-trial-guard.example.yaml: gate must be `OPT-GUARD-01`, got {og.get('gate')!r}")
        if og.get("frontier_branch") != "opt/linux-frontier" or og.get("authoritative_branch") != "main":
            errors.append("docs/specs/opt-trial-guard.example.yaml: expected frontier_branch=`opt/linux-frontier` and authoritative_branch=`main`")
        at = og.get("anti_tamper") or {}
        if at.get("execute_checker_from_trusted_base") is not True or at.get("execute_checker_working_dir_is_trusted_worktree") is not True:
            errors.append("docs/specs/opt-trial-guard.example.yaml: trusted-base checker execution and working-dir isolation must both be true")
        forbid = set(at.get("forbidden_paths_on_opt_branches") or [])
        for req_path in ("xtask/**", "tools/**", ".cargo/**", "rust-toolchain*", "engine-build-config.yaml", "formal/engine-classification-parity.yaml", ".github/**", "bench/fixtures/**"):
            if req_path not in forbid:
                errors.append(f"docs/specs/opt-trial-guard.example.yaml: forbidden_paths_on_opt_branches missing `{req_path}`")
        tier2_gates = set(((og.get("verification_tiers") or {}).get("tier2_functional_and_parity") or {}).get("gates") or [])
        if "CLASS-01" not in tier2_gates:
            errors.append("docs/specs/opt-trial-guard.example.yaml: tier2_functional_and_parity.gates missing `CLASS-01`")
        if (og.get("linux_opt_host") or {}).get("role") != "screening_host_never_deciding":
            errors.append("docs/specs/opt-trial-guard.example.yaml: linux_opt_host.role must be `screening_host_never_deciding`")

    reach_path = specs_dir / "device-reachability.example.yaml"
    if not reach_path.exists():
        errors.append("docs/specs/device-reachability.example.yaml: missing required DEV-REACH-01 cross-host reachability spec (ADR-0095)")
    else:
        dr = load_yaml(reach_path)
        if dr.get("gate") != "DEV-REACH-01":
            errors.append(f"docs/specs/device-reachability.example.yaml: gate must be `DEV-REACH-01`, got {dr.get('gate')!r}")
        if dr.get("forbid_simulator_or_emulator_substitution") is not True:
            errors.append("docs/specs/device-reachability.example.yaml: forbid_simulator_or_emulator_substitution must be true")
        codes = {s.get("code") for s in (dr.get("status_codes") or []) if isinstance(s, dict)}
        for req_code in ("reachable_local", "reachable_via_bridge", "locked_busy", "unreachable_offline", "wrong_execution_host", "host_cannot_drive_target"):
            if req_code not in codes:
                errors.append(f"docs/specs/device-reachability.example.yaml: status_codes missing `{req_code}`")
        devices = dr.get("devices") or {}
        for bad_dev in sorted(set(devices.keys()) & WITHDRAWN_DEVICES):
            errors.append(
                f"docs/specs/device-reachability.example.yaml: withdrawn non-Apple device `{bad_dev}` must not appear in devices (ADR-0101)"
            )
        matrix = dr.get("reachability_matrix") or {}
        exec_hosts = [did for did, dinfo in devices.items() if isinstance(dinfo, dict) and dinfo.get("can_execute_agents") is True]
        for host in exec_hosts:
            row = matrix.get(host)
            if not isinstance(row, dict):
                errors.append(f"docs/specs/device-reachability.example.yaml: reachability_matrix missing executing host `{host}`")
                continue
            missing_targets = sorted(set(devices.keys()) - set(row.keys()))
            if missing_targets:
                errors.append(
                    f"docs/specs/device-reachability.example.yaml: reachability_matrix[{host}] missing targets {missing_targets}"
                )
        if (dr.get("ticket_preflight_policy") or {}).get("verify_execution_host_match") is not True:
            errors.append("docs/specs/device-reachability.example.yaml: ticket_preflight_policy.verify_execution_host_match must be true")

        # Machine-check every non-Withdrawn card that declares execution_host or required_devices against DEV-REACH-01.
        valid_devices = set(devices.keys())
        r3_allowed_exec_hosts = {"floor-mac", "linux-opt-host", "any_with_bridge"}
        for tasks_dir in (root / "docs" / "r2-delivery" / "tasks", root / "docs" / "optimization-delivery" / "tasks"):
            if not tasks_dir.is_dir():
                continue
            for p in sorted(tasks_dir.glob("*.md")):
                raw = p.read_text(encoding="utf-8")
                m_fm = re.match(r"^---\n(.*?)\n---\n", raw, flags=re.S)
                if not m_fm:
                    continue
                fm_txt = m_fm.group(1)
                m_st = re.search(r'^status:\s*["\']?([^"\'\n]+)["\']?', fm_txt, flags=re.M)
                if m_st and m_st.group(1).strip() == "Withdrawn":
                    continue
                m_id = re.search(r'^id:\s*["\']?([^"\'\n]+)["\']?', fm_txt, flags=re.M)
                m_host = re.search(r'^execution_host:\s*["\']?([^"\'\n]+)["\']?', fm_txt, flags=re.M)
                m_devs = re.search(r'^required_devices:\s*\[([^\]]*)\]', fm_txt, flags=re.M)
                cid = m_id.group(1).strip() if m_id else p.name
                if m_host:
                    ehost = m_host.group(1).strip()
                    if ehost not in r3_allowed_exec_hosts:
                        errors.append(
                            f"{p.relative_to(root)} ({cid}): execution_host must be in {sorted(r3_allowed_exec_hosts)}, got {ehost!r}"
                        )
                if m_devs is not None:
                    raw_items = [x.strip().strip("\"'") for x in m_devs.group(1).split(",") if x.strip()]
                    for dev in raw_items:
                        if dev not in valid_devices:
                            errors.append(
                                f"{p.relative_to(root)} ({cid}): unknown or withdrawn required_devices entry `{dev}` (not in device-reachability.example.yaml)"
                            )

    cls_path = specs_dir / "engine-classification-parity.example.yaml"
    if not cls_path.exists():
        errors.append("docs/specs/engine-classification-parity.example.yaml: missing required CLASS-01 classification parity spec (ADR-0096)")
    else:
        cp = load_yaml(cls_path)
        if cp.get("gate") != "CLASS-01":
            errors.append(f"docs/specs/engine-classification-parity.example.yaml: gate must be `CLASS-01`, got {cp.get('gate')!r}")
        if cp.get("canonical_path_in_inference") != "formal/engine-classification-parity.yaml":
            errors.append("docs/specs/engine-classification-parity.example.yaml: canonical_path_in_inference must be `formal/engine-classification-parity.yaml`")
        if cp.get("checker_command") != "cargo xtask verify-classification":
            errors.append("docs/specs/engine-classification-parity.example.yaml: checker_command must be `cargo xtask verify-classification`")
        anchor = cp.get("reference_anchor") or {}
        if anchor.get("forbid_chaining_against_previous_step") is not True or anchor.get("protected_under_pol01") is not True:
            errors.append("docs/specs/engine-classification-parity.example.yaml: reference_anchor must enforce non-chaining and POL-01 protection")
        if not anchor.get("probes_fixture_path"):
            errors.append("docs/specs/engine-classification-parity.example.yaml: reference_anchor missing `probes_fixture_path`")
        frozen_refs = anchor.get("frozen_reference_files") or {}
        for req_ref in ("floor_mac", "floor_mobile", "linux_x86_64"):
            if not isinstance(frozen_refs.get(req_ref), dict) or not (frozen_refs[req_ref]).get("path"):
                errors.append(f"docs/specs/engine-classification-parity.example.yaml: frozen_reference_files missing `{req_ref}.path`")
        models_list = [m for m in (cp.get("same_models_under_test") or []) if isinstance(m, dict)]
        model_ids = {m.get("model_id") for m in models_list}
        if not {"basal-omni-pico", "pico-t"}.issubset(model_ids):
            errors.append(f"docs/specs/engine-classification-parity.example.yaml: same_models_under_test must include basal-omni-pico and pico-t, got {sorted(model_ids)}")
        for m in models_list:
            for be in m.get("required_backends_r2_r3") or []:
                if not isinstance(be, dict) or not be.get("reference_file"):
                    errors.append(f"docs/specs/engine-classification-parity.example.yaml: backend entry under `{m.get('model_id')}` missing `reference_file`")
        langs = cp.get("languages") or {}
        if not {"overall", "en", "pl"}.issubset(set(langs.get("required_slices") or [])) or langs.get("require_per_language_pass") is not True or langs.get("require_per_model_pass") is not True:
            errors.append("docs/specs/engine-classification-parity.example.yaml: languages must require overall/en/pl per-language and per-model pass")
        inv = cp.get("invariants") or {}
        tok_inv = inv.get("tokenization_identity") or {}
        if tok_inv.get("require_exact_post_nfc_token_ids") is not True or tok_inv.get("require_exact_state_end") is not True or tok_inv.get("require_exact_option_code_ids") is not True:
            errors.append("docs/specs/engine-classification-parity.example.yaml: tokenization_identity must enforce exact post-NFC token_ids, state_end, and option code_ids")
        sanity_inv = inv.get("functional_sanity") or {}
        if sanity_inv.get("require_reference_passes_all_probes_at_freeze") is not True or not sanity_inv.get("probes_fixture_path"):
            errors.append("docs/specs/engine-classification-parity.example.yaml: functional_sanity must pin probes_fixture_path and reference admission check at freeze")
        if (inv.get("multi_question_and_state_isolation") or {}).get("require_zero_unexpected_order_flips") is not True:
            errors.append("docs/specs/engine-classification-parity.example.yaml: multi_question_and_state_isolation.require_zero_unexpected_order_flips must be true")

        def _num(val: Any) -> float | None:
            return float(val) if isinstance(val, (int, float)) and not isinstance(val, bool) else None

        parity_cfg = inv.get("classification_parity_and_non_inferiority") or {}
        if parity_cfg.get("decision_thresholds") != [0.5, 0.7, 0.85]:
            errors.append("docs/specs/engine-classification-parity.example.yaml: decision_thresholds must be [0.5, 0.7, 0.85]")
        band = _num(parity_cfg.get("threshold_band_abs_margin"))
        out_flips = _num(parity_cfg.get("max_flips_outside_threshold_band"))
        sd_flip = _num(parity_cfg.get("max_flip_rate_pct_same_device"))
        prob_diff = _num(parity_cfg.get("max_abs_calibrated_prob_diff"))
        logit_diff = _num(parity_cfg.get("max_abs_centered_option_logit_diff"))
        cos_sd = _num(parity_cfg.get("min_top16_logit_cosine_same_device"))
        cos_cb = _num(parity_cfg.get("min_top16_logit_cosine_cross_backend"))
        if (
            band is None or not (0.0 < band <= 0.01)
            or out_flips is None or out_flips != 0.0
            or sd_flip is None or not (0.0 <= sd_flip <= 0.5)
            or prob_diff is None or not (0.0 < prob_diff <= 0.01)
            or logit_diff is None or not (0.0 < logit_diff <= 0.01)
            or cos_sd is None or not (0.9999 <= cos_sd <= 1.0)
            or cos_cb is None or not (0.999 <= cos_cb <= 1.0)
        ):
            errors.append("docs/specs/engine-classification-parity.example.yaml: parity bounds invalid or exceeded (require 0 outside-band flips, <= 0.5% same-device raw flip, <= 0.01 prob/logit, cosine >= 0.9999/0.999)")
        gt = parity_cfg.get("ground_truth_non_inferiority") or {}
        min_lbl = _num(gt.get("min_labeled_items_per_slice"))
        gt_err = _num(gt.get("max_additional_errors_outside_threshold_band"))
        d_acc = _num(gt.get("min_delta_accuracy_vs_r1_ref"))
        d_f1 = _num(gt.get("min_delta_f1_vs_r1_ref"))
        d_brier = _num(gt.get("max_delta_brier_vs_r1_ref"))
        d_ece = _num(gt.get("max_delta_ece_10_bin_vs_r1_ref"))
        if (
            min_lbl is None or min_lbl < 1
            or gt_err is None or gt_err != 0.0
            or d_acc is None or not (-0.01 <= d_acc <= 0.0)
            or d_f1 is None or not (-0.01 <= d_f1 <= 0.0)
            or d_brier is None or not (0.0 <= d_brier <= 0.005)
            or d_ece is None or not (0.0 <= d_ece <= 0.005)
        ):
            errors.append("docs/specs/engine-classification-parity.example.yaml: ground_truth_non_inferiority bounds invalid or exceeded")
        modes = cp.get("execution_modes") or {}
        if (modes.get("ci_synthetic") or {}).get("runs_on") != "ubuntu-latest":
            errors.append("docs/specs/engine-classification-parity.example.yaml: execution_modes.ci_synthetic.runs_on must be `ubuntu-latest`")
        if (modes.get("linux_screening") or {}).get("runs_on") != "linux-opt-host":
            errors.append("docs/specs/engine-classification-parity.example.yaml: execution_modes.linux_screening.runs_on must be `linux-opt-host`")
        if set((modes.get("full_models_physical") or {}).get("runs_on") or []) != {"floor-mac", "floor-mobile"}:
            errors.append("docs/specs/engine-classification-parity.example.yaml: execution_modes.full_models_physical.runs_on must be [floor-mac, floor-mobile]")
        seeded_ids = {s.get("id") for s in (cp.get("seeded_negative_defects") or []) if isinstance(s, dict)}
        req_seeded = {f"SEED-CLASS-0{i}" for i in range(1, 8)}
        if not req_seeded.issubset(seeded_ids):
            errors.append(f"docs/specs/engine-classification-parity.example.yaml: missing seeded negative defects {sorted(req_seeded - seeded_ids)}")

    # Verify CLASS-R2-01 DAG wiring directly in r2_checks (not only in unit tests).
    r2_tasks_dir = root / "docs" / "r2-delivery" / "tasks"
    if r2_tasks_dir.is_dir():
        def _card_deps(glob_pat: str) -> set[str]:
            matches = sorted(r2_tasks_dir.glob(glob_pat))
            if not matches:
                return set()
            m_dep = re.search(r"^depends_on:\s*\[([^\]]*)\]", matches[0].read_text(encoding="utf-8"), flags=re.M)
            if not m_dep:
                return set()
            return {x.strip().strip("\"'") for x in m_dep.group(1).split(",") if x.strip()}

        cls_deps = _card_deps("CLASS-R2-01-*.md")
        if not {"ENG-04b", "ENG-04c", "FV-03", "DEV-REACH-R2-01"}.issubset(cls_deps):
            errors.append(f"CLASS-R2-01 must depend on ENG-04b, ENG-04c, FV-03, and DEV-REACH-R2-01 (got {sorted(cls_deps)})")
        if "CLASS-R2-01" not in _card_deps("ENG-05-*.md"):
            errors.append("ENG-05 must depend on CLASS-R2-01 (CLASS-01 gates llama.cpp removal)")
        if "CLASS-R2-01" not in _card_deps("OPT-GUARD-R2-01-*.md"):
            errors.append("OPT-GUARD-R2-01 must depend on CLASS-R2-01 (CLASS-01 wired into opt-trial)")

    errors.extend(_check_r2_anti_regression_specs(root=root, load_yaml=load_yaml))
    return errors


def check_r2_dag_and_readme(
    root: Path,
    r1_tasks: dict[str, dict[str, Any]],
    r2_tasks: dict[str, dict[str, Any]],
    opt_tasks: dict[str, dict[str, Any]],
) -> list[str]:
    """Validate R1–R3 DAG release boundaries, ADR-0101 gates, non-Withdrawn/non-Merged deps, and README parity."""
    errors: list[str] = []
    all_cards = {**r1_tasks, **r2_tasks, **opt_tasks}
    r2_readme = root / "docs" / "r2-delivery" / "README.md"
    readme_text = r2_readme.read_text(encoding="utf-8") if r2_readme.exists() else ""

    for cid, cdata in sorted(r2_tasks.items()):
        status = cdata.get("status")
        if status == "Withdrawn":
            continue
        rel = cdata.get("release")
        if rel not in RELEASE_ORDER or rel == "R1":
            errors.append(
                f"docs/r2-delivery/tasks/{cdata['file']} ({cid}): non-Withdrawn card must declare release in {{R2, R3}}, got {rel!r} (ADR-0101)"
            )
        repo = str(cdata.get("repository", ""))
        if rel == "R2":
            allowed_r2_repos = (
                {"github.com/bajor/unpolar-inference"}
                if cid == "R2-03"
                else {"github.com/bajor/unpolar-architecture"}
            )
            if repo not in allowed_r2_repos:
                errors.append(
                    f"docs/r2-delivery/tasks/{cdata['file']} ({cid}): R2 card must belong to {sorted(allowed_r2_repos)}, got `{repo}` (ADR-0101)"
                )
            if f"(tasks/{cdata['file']})" not in readme_text:
                errors.append(f"R2 card `{cid}` (`{cdata['file']}`) missing link in docs/r2-delivery/README.md")
        for dep in cdata["deps"]:
            dep_card = all_cards.get(dep)
            if not dep_card:
                continue
            dep_status = dep_card.get("status")
            if dep_status in {"Withdrawn", "Merged"}:
                errors.append(f"Card `{cid}` ({status}) depends on `{dep_status}` card `{dep}`")
            if rel in RELEASE_ORDER:
                dep_rel = dep_card.get("release") or ("R1" if dep in r1_tasks and dep_status != "Deferred" else None)
                if dep_rel in RELEASE_ORDER and RELEASE_ORDER[dep_rel] > RELEASE_ORDER[rel]:
                    errors.append(f"Card `{cid}` (release {rel}) depends on higher-release card `{dep}` ({dep_rel})")

    for oid, odata in sorted(opt_tasks.items()):
        status = odata.get("status")
        if status == "Withdrawn":
            continue
        rel = odata.get("release")
        if rel not in {"R2", "R3"}:
            errors.append(
                f"docs/optimization-delivery/tasks/{odata['file']} ({oid}): non-Withdrawn card must declare release in {{R2, R3}}, got {rel!r} (ADR-0101)"
            )
        if rel == "R2" and f"(../optimization-delivery/tasks/{odata['file']})" not in readme_text:
            errors.append(
                f"R2 optimization-research card `{oid}` (`{odata['file']}`) missing link in docs/r2-delivery/README.md"
            )
        for dep in odata["deps"]:
            dep_card = all_cards.get(dep)
            if not dep_card:
                continue
            dep_status = dep_card.get("status")
            if dep_status in {"Withdrawn", "Merged"}:
                errors.append(f"Optimization card `{oid}` ({status}) depends on `{dep_status}` card `{dep}`")
            if rel in RELEASE_ORDER:
                dep_rel = dep_card.get("release") or ("R1" if dep in r1_tasks and dep_status != "Deferred" else None)
                if dep_rel in RELEASE_ORDER and RELEASE_ORDER[dep_rel] > RELEASE_ORDER[rel]:
                    errors.append(f"Optimization card `{oid}` (release {rel}) depends on higher-release card `{dep}` ({dep_rel})")

    for cid, cdata in sorted(r1_tasks.items()):
        if cdata.get("status") != "Deferred":
            continue
        rel = cdata.get("release")
        if rel not in {"R2", "R3"}:
            errors.append(
                f"Deferred R1-dir card `{cid}` must declare release in {{R2, R3}}, got {rel!r} (ADR-0101)"
            )
        for dep in cdata["deps"]:
            dep_card = all_cards.get(dep)
            if dep_card and dep_card.get("status") in {"Withdrawn", "Merged"}:
                errors.append(f"Deferred R1-dir card `{cid}` depends on `{dep_card.get('status')}` card `{dep}`")

    # ADR-0101 structural invariants: R2 research closure -> R3-DEC-01 owner gate ->
    # R3-DEC-02 backlog reconciliation -> conditional Rust engine (ENG-*) and R3 BYOM after O15.
    r2_02 = r2_tasks.get("R2-02")
    if not r2_02 or r2_02.get("status") == "Withdrawn":
        errors.append("Missing required R2 closure card `R2-02` (ADR-0101)")
    else:
        if r2_02.get("owner_gate") != "true":
            errors.append("R2 closure card `R2-02` must set `owner_gate: true` (ADR-0101)")
        missing_r2_deps = {"R2-01", "R2-03", "O01", "O02", "O03", "O04", "O13"} - set(r2_02["deps"])
        if missing_r2_deps:
            errors.append(f"R2 closure card `R2-02` missing required dependencies {sorted(missing_r2_deps)} (ADR-0101)")

    r3_dec_01 = r2_tasks.get("R3-DEC-01")
    if not r3_dec_01 or r3_dec_01.get("status") == "Withdrawn":
        errors.append("Missing required R3 decision gate card `R3-DEC-01` (ADR-0101)")
    else:
        if r3_dec_01.get("owner_gate") != "true":
            errors.append("R3 decision gate card `R3-DEC-01` must set `owner_gate: true` (ADR-0101)")
        if "R2-02" not in r3_dec_01["deps"]:
            errors.append("R3 decision gate card `R3-DEC-01` must depend on `R2-02` (ADR-0101)")

    r3_dec_02 = r2_tasks.get("R3-DEC-02")
    if not r3_dec_02 or r3_dec_02.get("status") == "Withdrawn":
        errors.append("Missing required R3 backlog reconciliation card `R3-DEC-02` (ADR-0101)")
    elif "R3-DEC-01" not in r3_dec_02["deps"]:
        errors.append("R3 backlog reconciliation card `R3-DEC-02` must depend on `R3-DEC-01` (ADR-0101)")

    for eng_entry in ("ENG-01", "ENG-06"):
        if eng_entry in r2_tasks and r2_tasks[eng_entry].get("status") != "Withdrawn":
            if "R3-DEC-02" not in r2_tasks[eng_entry]["deps"]:
                errors.append(
                    f"Conditional Rust engine card `{eng_entry}` must depend on `R3-DEC-02` until decided (ADR-0101)"
                )

    if "BYOM-01" in r2_tasks and r2_tasks["BYOM-01"].get("status") != "Withdrawn":
        if "O15" not in r2_tasks["BYOM-01"]["deps"]:
            errors.append("Post-optimization card `BYOM-01` must depend on `O15` (ADR-0101)")

    return errors
