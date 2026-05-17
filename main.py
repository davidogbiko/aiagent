import argparse
import os
import sys

import config
from dotenv import load_dotenv
from google import genai
from google.genai import types
from prompts import system_prompt
from functions.call_functions import available_functions, call_function

load_dotenv()
api_key = os.environ.get("GEMINI_API_KEY")
client = genai.Client(api_key=api_key)

parser = argparse.ArgumentParser(description="Agent Smith")
parser.add_argument("user_prompt", type=str, help="User prompt")
parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
args = parser.parse_args()

if not api_key:
    print("Error: GEMINI_API_KEY not set in environment or .env file")
    sys.exit(1)

if not args.user_prompt:
    parser.error("user_prompt is required")

messages = [
    types.Content(role="user", parts=[types.Part(text=args.user_prompt)]),
]



for _ in range(config.MAX_ITERATIONS):
    try:
        content = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=messages,
            config=types.GenerateContentConfig(system_instruction=system_prompt, tools=[available_functions]),
        )
    except Exception as e:
        print(f"Error: Failed to generate content: {e}")
        sys.exit(1)

    if args.verbose:
        if content.usage_metadata:
            usage = content.usage_metadata
            print(
                f"User prompt: {args.user_prompt}\nPrompt tokens: {usage.prompt_token_count}\nResponse tokens: {usage.candidates_token_count}"
            )
        else:
            print(f"User prompt: {args.user_prompt}\nNo usage metadata available")

    if content.candidates:
        for candidate in content.candidates:
            messages.append(candidate.content)

    functions = content.function_calls
    if functions:
        function_results = []
        for function in functions:
            function_call_result = call_function(function, verbose=args.verbose)
            if not function_call_result.parts:
                raise Exception("Function call result has no parts")
            if not function_call_result.parts[0].function_response:
                raise Exception("Function call result has no function response")
            if not function_call_result.parts[0].function_response.response:
                raise Exception("Function call result has no response")
            function_results.append(function_call_result.parts[0])
            if args.verbose:
                print(f"-> {function_call_result.parts[0].function_response.response}")
        messages.append(types.Content(role="user", parts=function_results))
    elif not content.text:
        print("Error: Empty response from API")
        sys.exit(1)
    else:
        print(content.text)
        break
else:
    print("Error: Maximum iterations reached without a final response.")
    sys.exit(1)
