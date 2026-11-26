# M-2026-11-26 experiment 33.14: the documents page without an Entire account

**Experiment:** [33.14](../../33-r1-experiments.md#3314-the-documents-page-without-an-entire-account).
Can a person without an Entire account open a public Entire repository's file
page in Safari and copy a document's text?

**Result: not answered, and the two missing pieces are named.** Anonymous HTTP
requests show that entire.com serves its marketing page and its login page to
a logged-out client, redirects a trail page to `/login`, and answers a
repository path with a 200 that carries a client-rendered application shell
and no content. Whether that shell then shows a document or a sign-in wall
cannot be decided from HTTP, and no public test repository exists to try.

Captured 2026-11-26 UTC from the floor Mac, with `curl`, no cookies and no
credentials.

## 1. What was requested and what came back

**[measured]**

| URL | Status | Body |
|---|---|---|
| `https://entire.com/` | 200 | 426,337 bytes, `<title>Entire · The Git forge for agents</title>` |
| `https://entire.com/login` | 200 | 11,358 bytes |
| `https://entire.com/et/unpolar/unpolar-architecture` | 200 | 90,179 bytes, an application shell with no repository name, file list or sign-in text in the HTML |
| `https://entire.com/et/unpolar/-/trails/5` | **307** | redirect to `https://entire.com/login?next=/et/unpolar/-/trails/5` |
| `https://entire.com/explore` | 404 | |
| `https://entire.com/entireio/cli/-/files/README.md` | 404 | |

So the server does distinguish: a trail page refuses an anonymous client with
a redirect, while a repository path returns a shell. The shell renders its
content in the browser, so the anonymous outcome is decided by code this
measurement did not run.

## 2. Why it stops here

1. **No public test repository.** 33.14's method needs one with a single JSON
   file. Creating a repository is `entire repo`, which `entire agent-help`
   lists among the commands an agent should suggest and not run, and
   `et/unpolar/unpolar-architecture` is not public.
2. **No browser.** The decisive step is a logged-out private window. The
   Mac's GUI session was locked for this run, so Safari could not be driven,
   and the floor iPhone was locked as well.

## 3. What would answer it

In this order, by the owner or with the owner's authorization:

1. Create a public repository with one JSON file in `documents/`, for example
   `et/unpolar/unpolar-sites-public-test`.
2. Open its file page in a private Safari window on the floor Mac and the
   floor iPhone, logged out, and try to select and copy the text.
3. Record the result here and in
   [ADR-0038 decision 5](../../adr/0038-site-plugins-repository.md).

Until then [ADR-0038 decision 5](../../adr/0038-site-plugins-repository.md)
and the app's documents link stay `[assumption]`, and the fallback it names,
a page that needs no account, stays open. The 307 on the trail page is weak
evidence that project-scoped pages require a session, which is a reason to
plan for the fallback rather than against it **[assumption]**.
