import os
from anthropic import Anthropic
client = Anthropic(
  api_key=os.environ["ANTHROPIC_API_KEY"]
)
message = client.messages.create(
  model="claude-sonnet-4-5",
  max_tokens=100,
  messages=[
    {"role": "user", "content": "Antworte kurz: Claude ist verbunden!"}
  ]
)
print(message.content[0].text)
