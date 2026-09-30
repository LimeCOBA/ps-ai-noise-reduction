def process(source: str, prompt: str) -> str:
    if not prompt:
        return source

    return "\n".join(
        line
        for line in source.splitlines()
        if prompt.lower() in line.lower()
    )