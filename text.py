from urllib import response
import openai

functions = [
    {
        "name": "get_current_weather",
        "description": "Get the current weather in a given location",
        "parameters": {
            "type": "object",
            "properties": {
                "location": {
                    "type": "string",
                    "description": "The city and state, e.g. San Francisco, CA"
                },
                "unit": {
                    "type": "string",
                    "enum": ["celsius", "fahrenheit"],
                    "default": "celsius",
                    "description": "The unit of temperature to use"
                }
            },
            "required": ["location"]
        }
    }
]

reponse = openai.ChatCompletion.create(
    model = "gpt-3.5-turbo-0613",
    messages = [
        {
            "role": "system",
            "content": "You are a helpful assistant that provides weather information."
        },
        {
            "role": "user",
            "content": "What's the weather like in San Francisco, CA?"
        }
    ],
    function= functions,
    function_call = "auto"
)
if reponse['choices'][0]['finish_reason'] == 'function_call':
    function_call = response['choices'][0]['message']['function_call']
    print(f"Function name: {function_call['name']}")
    print(f"Arguements: {function_call['arguments']}")