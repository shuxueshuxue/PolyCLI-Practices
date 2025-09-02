# PolyCLI-Practices

Practice projects and experiments using the [PolyCLI](https://github.com/Supie-Agent-Lab/PolyCLI) framework.

## Projects

### file_tree_planner/
A file tree planning system using PolyCLI's multi-agent orchestration with an A-B-A-B loop pattern:
- **Planner Agent**: Creates file tree structures based on requirements
- **Checker Agent**: Critically reviews trees against best practices
- **System Loop**: Iterates until all checklist items pass

Features:
- Structured output using Pydantic models
- Session registry for web control panel
- Automatic caching for faster iteration
- System-determined verdict based on checklist

## Setup

1. Install PolyCLI:
```bash
pip install polyagent
```

2. Configure models.json with your LLM credentials (see PolyCLI docs)

3. Run projects:
```bash
cd file_tree_planner
python file_tree_loop.py
```

## License

MIT