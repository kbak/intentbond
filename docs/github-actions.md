# Check a pull request with GitHub Actions

This workflow checks what would land on the target branch. The baseline is the
target commit from the PR event. The candidate is GitHub's test merge commit for
that event. Both are passed explicitly to `ib check`, which reads the checking
policy committed at the baseline. [GitHub's pull request event](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#how-the-merge-branch-affects-your-workflow)

The job reports whether automation passed. If a selected change needs semantic
review, the job summary lists what changed. To use this as a merge gate, require
both the **IntentBond automated checks** status check and an approving PR review
in the target branch's rules. Enable dismissal of stale approvals so changes
pushed after approval get another review.

Once the target branch has an accepted IntentBond scope, copy this workflow to
`.github/workflows/intentbond.yml`. Add your usual test dependency setup at the
marked step so the test command in your scope can run on the hosted runner.

```yaml
name: IntentBond
on: pull_request
permissions:
  contents: read

jobs:
  check:
    name: IntentBond automated checks
    runs-on: ubuntu-24.04
    steps:
      - uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7
        with:
          ref: ${{ github.sha }}
          fetch-depth: 0
          persist-credentials: false
      - uses: actions/setup-python@5fda3b95a4ea91299a34e894583c3862153e4b97 # v7
        with:
          python-version: '3.12'
      - uses: actions/setup-java@de7274f081f381c8f8158605e0321c36c376e2e6 # v6
        with:
          distribution: temurin
          java-version: '17'
      - name: Install IntentBond and OpenFastTrace
        run: |
          python -m pip install 'git+https://github.com/kbak/intentbond.git@fa69e573c87ac427f7437caf66f6da15e5d83e75'
          ib install-oft
      # Add the project's test dependency setup here.
      - name: Check the proposed merge
        env:
          BASE: ${{ github.event.pull_request.base.sha }}
          CANDIDATE: ${{ github.sha }}
        run: |
          status=0
          out="$RUNNER_TEMP/intentbond-check"
          ib check --base "$BASE" --candidate "$CANDIDATE" --out "$out" || status=$?
          case "$status" in
            0) echo "Automated checks passed. No selected changes need semantic review." ;;
            4) echo "Automated checks passed. **Semantic review required** for these changes:"
               echo '<pre>'
               jq -r '.changes[] | (.path // .after.id // .before.id) | @json | @html' "$out/review.json"
               echo '</pre>' ;;
            *) echo "IntentBond check failed. See the check step for diagnostics." ;;
          esac >> "$GITHUB_STEP_SUMMARY"
          if [ "$status" -ne 4 ]; then exit "$status"; fi
```

For example, changing a requirement's wording can leave its linked tests green.
IntentBond returns `review_required` (exit 4), and the summary names the changed
item and selected files. The reviewer reads the full PR diff and decides whether
the implementation and assertions satisfy the revised promise. The workflow
treats exit 4 as successful automation because the branch rule enforces approval
separately. Failed checks, setup errors and empty scopes still fail the job.

See the [check contract](contract.md#exit-codes-and-verification) for all outcomes
and the [evidence-sharing guidance](contract.md#sharing-evidence) if you also
want to retain reports after the runner exits.
