# Contributing to HydratEx

Thank you for your interest in contributing to HydratEx.

## Reporting Issues

Please include:
- Guest species and state inputs (`T`, `P`, or sweep bounds)
- Selected EOS (`--eos`) and ACM (`--acm`) flags
- Full terminal traceback or unexpected output

## Local Setup

```bash
git clone https://github.com/Harshal-Dongre/HydratEx.git
cd HydratEx
pip install -e ".[dev]"
pytest