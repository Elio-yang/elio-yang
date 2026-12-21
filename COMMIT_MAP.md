# Commit map

This is a draft. The first scan has not run; the image is a placeholder.

The scanner lists repositories available to its token, enumerates their branches, and queries commits authored by the configured GitHub login. It deduplicates by SHA and renders counts by author date in UTC for the last 365 days. Non-default branches are included.

This is not GitHub's contribution graph. Deleted or inaccessible branches, repositories outside the token's scope, unlinked authors and co-author-only credits may be missing. API filtering and rate limits can also affect coverage. A failed scan does not write a new image. Check the result against known commits before relying on it.

The SVG contains daily aggregate counts and a total, not repository names or commit messages. This repository is public, so those counts, including activity from private repositories, will be public.

## Operation

The workflow is manual only; it has no schedule. It generates the SVG and commits it to the selected branch. GitHub requires a workflow_dispatch file on the default branch before it can be run from the Actions UI.

To include private repositories, the scanner needs a token available as the Actions secret PROFILE_SCAN_TOKEN. GitHub documents Metadata read for listing repositories and Contents read for listing commits. A fine-grained token is limited to its resource owner and granted repositories; it may not cover private repositories in other organizations. Do not put the token in a file or log. No token has been created or configured as part of this draft.

References: [List repositories](https://docs.github.com/en/rest/repos/repos#list-repositories-for-the-authenticated-user) · [List commits](https://docs.github.com/en/rest/commits/commits#list-commits)
