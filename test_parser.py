def parse_gemini_content(content):
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        text_blocks = []
        for block in content:
            if isinstance(block, dict) and block.get("type") == "text":
                text_blocks.append(block.get("text", ""))
            elif isinstance(block, str):
                text_blocks.append(block)
        return "".join(text_blocks)
    return str(content)

mock_response = [{'type': 'text', 'text': 'Jawaban bersih AI.', 'extras': {'signature': '12345xyz'}}]
print("PARSED:", parse_gemini_content(mock_response))
