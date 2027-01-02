SHELL := /bin/sh
REX_OFFLOAD := python3 .agents/skills/linux-offload/scripts/rex_offload.py
_IS_DARWIN := $(filter Darwin,$(shell (uname -s || /usr/bin/uname -s || /bin/uname -s) 2>/dev/null))
_SHOULD_OFFLOAD := $(if $(and $(_IS_DARWIN),$(strip $(UNPOLAR_LINUX_HOST)),$(if $(filter 1,$(UNPOLAR_LOCAL_ONLY)),,yes)),1,0)

export UNPOLAR_OFFLOAD_CMD = $(value CMD)

.PHONY: mac-preflight check-offload-tool check-local check offload-check offload-cmd

mac-preflight:
	$(REX_OFFLOAD) --mac-preflight

check-offload-tool:
	python3 -m unittest discover -s .agents/skills/linux-offload/tests -p "test_*.py"

check-local: check-offload-tool
	python3 .agents/skills/verify-unpolar-architecture/scripts/verify_architecture.py all --evidence-dir /tmp/verify-unpolar-architecture-proof
	python3 .agents/skills/implement-next-r1-ticket/scripts/next_ticket.py --check
	python3 .agents/skills/implement-next-r1-ticket/scripts/next_ticket.py --release R2 --check
	python3 .agents/skills/implement-next-r1-ticket/scripts/next_ticket.py --release R3 --check
	python3 .agents/skills/implement-next-r1-ticket/scripts/next_ticket.py --release OPT --check

check:
ifeq ($(_SHOULD_OFFLOAD),1)
	$(REX_OFFLOAD) -- make check-local
else
	$(MAKE) check-local
endif

offload-check:
	$(REX_OFFLOAD) -- make check-local

offload-cmd:
	$(REX_OFFLOAD) --cmd-env UNPOLAR_OFFLOAD_CMD
