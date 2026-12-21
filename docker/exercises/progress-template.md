# Docker practice · personal progress sheet

[Practice studio](https://github.com/iulucan/devops-zoo/blob/main/docker/exercises/README.md) · [Scoring rubric](https://github.com/iulucan/devops-zoo/blob/main/docker/exercises/README.md#how-to-use-an-answer)

For visual charts on GitHub, use [My Learning Progress](https://github.com/iulucan/devops-zoo/blob/main/docs/progress/README.md)
and its [recording guide](https://github.com/iulucan/devops-zoo/blob/main/docs/progress/recording.md).
This worksheet is a place to think and take notes; editing it does not update
the dashboard. The charts read the separately recorded JSON assessment.

Copy this file into a fresh local ignored note or a practice issue. Its empty
fields are a template, not recorded completion. From repository root:

```bash
mkdir -p .lab-output/docker-practice
cp docker/exercises/progress-template.md \
  ".lab-output/docker-practice/session-$(date +%Y%m%d-%H%M%S)-$$.md"
```

Navigation points to the published workbook so links continue to work after you
copy the note to a different directory. Before publication, use the original
workbook in your local feature-branch checkout.

## Session

- Date:
- Goal for this session:
- Source revision (`git rev-parse HEAD`, optional):
- Route: question-only / guided commands / capstone
- Actual Engine/Compose version if commands were run:

## Topic score and observation

Each station has five core questions worth 0–2 points each. Do not mark a command
challenge as run merely because you read its solution.

| Station | Core points | Mini challenge | One observation or misconception |
| --- | --- | --- | --- |
| 01 · Architecture | /10 | not run | |
| 02 · Lifecycle | /10 | not run | |
| 03 · Images/cache | /10 | not run | |
| 04 · Dockerfile | /10 | not run | |
| 05 · Networking | /10 | not run | |
| 06 · Storage | /10 | not run | |
| 07 · Compose | /10 | not run | |
| 08 · Registry identity | /10 | not run | |
| 09 · Security | /10 | not run | |
| 10 · Diagnosis | /10 | not run | |
| **Total** | **/100** | | |

Use **not run → observed → reproduced** for command work. A question-only session
is useful even when every mini challenge is still not run.

## Explain one result

- My prediction:
- What I actually observed:
- Why they matched or differed:
- Smallest next check/change:
- Two stations to revisit:

## Capstone record

- Not run / observed / reproduced:
- Why internal health passed while the original host request failed:
- Evidence of corrected HTTP and data retained across replacement:
- Owned resource names and cleanup result:

## Before finishing

- [ ] I distinguish a source/reference answer from my actual observation.
- [ ] I removed the containers/network/volumes/tags created for this session.
- [ ] I recorded useful nonsecret outcomes instead of whole environment/config dumps.
- [ ] I can explain one corrected misconception without looking at the answer.

Keep credentials, tokens, personal Docker configuration and application data out
of any shared note. The authored workbook and automated fixture evidence are
separate from this personal repetition record.
