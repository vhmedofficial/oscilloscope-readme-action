# Oscilloscope README Action

[![License: MIT](https://img.shields.io/badge/License-MIT-34D399?style=flat-square)](LICENSE)

Drop-in GitHub Action that generates an animated phosphor oscilloscope SVG (`sine`, `pwm`, `triangle`, or `otdr`) for your GitHub profile README. Zero npm/Docker build overhead.

## Quick Setup (5 Lines)

Add `.github/workflows/oscilloscope.yml` to your profile repository:

```yaml
name: Update Oscilloscope Telemetry
on:
  workflow_dispatch:
  schedule:
    - cron: '0 0 * * *'

permissions:
  contents: write

jobs:
  scope:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: vhmedofficial/oscilloscope-readme-action@v1
        with:
          title: 'AHMED MONTASER // LAB TELEMETRY'
          subtitle: 'ROS 2 • KiCad • ESP32 • MCP'
          waveform: 'pwm' # sine | pwm | triangle | otdr
          duty: '40'
          accent: '#34d399'
          output: 'telemetry.svg'
      - run: |
          git config user.name "github-actions[bot]"
          git config user.email "github-actions[bot]@users.noreply.github.com"
          git add telemetry.svg
          git diff --staged --quiet || git commit -m "chore: update oscilloscope telemetry"
          git push
```

Then embed it in your `README.md`:

```markdown
![Live Oscilloscope Telemetry](./telemetry.svg)
```
