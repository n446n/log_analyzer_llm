from pathlib import Path
import anthropic

def read_log(log_file):
    with open(log_file, encoding="utf-8-sig") as f:
        lines = f.readlines()
    return lines

def find_errors(lines):
    result = []
    for line in lines:
        if "ERROR" in line:
            result.append(line)
        elif "WARNING" in line:
            result.append(line)
        elif "CRITICAL" in line:
            result.append(line)
    return result

def explain_errors(errors):
    client = anthropic.Anthropic()
    message = client.messages.create(
        model="claude-haiku-5-5",
        max_tokens=500,
        messages=[{"role": "user", "content": build_prompt(errors)}],
    )
    for block in message.content:
        if block.type == "text":
            return block.text

def build_prompt(errors):
    prompt = "以下のログから、考えられる原因の候補を、日本語で簡潔に挙げてください。確定ではなく、候補として答えてください。候補は3つまでにしてくださいMarkdownの記号（**や#など）は使わず、普通の文章で書いてください。"
    error_lines_text = "\n".join(errors)
    return prompt + "\n" + error_lines_text

def analyze_folder(folder):
    result = {}
    for log_path in Path(folder).glob("*.log"):
        lines = read_log(log_path)
        errors = find_errors(lines)
        result[log_path.name] = errors
    return result

def analyzer():
    for log_path in Path("logs").glob("*.log"):
        lines = read_log(log_path)
        errors = find_errors(lines)
        print(log_path)
        if len(errors) == 0:
            print("エラーは見つかりませんでした")
        else:
            for line in errors:
                print(line.strip())
            print(explain_errors(errors))



if __name__ == "__main__":
    analyzer()