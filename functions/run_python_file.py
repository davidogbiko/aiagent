import os, subprocess
from google.genai import types

def run_python_file(working_directory, file_path, args=None):
    try:
        wd = os.path.abspath(working_directory)
        fp = os.path.normpath(os.path.join(wd, file_path))
        if os.path.commonpath([wd, fp]) != wd:
            return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'
        if not os.path.isfile(fp):
            return f'Error: "{file_path}" does not exist or is not a regular file'
        if not fp.endswith(".py"):
            return f'Error: "{file_path}" is not a Python file'

        command = ["python", fp]
        if args:
            command.extend(args)

        output = subprocess.run(command, cwd=wd, text=True, timeout=30, capture_output=True)

        parsed_output = ""
        if output.returncode != 0:
            parsed_output += f'Process exited with code {output.returncode}\n'
        if output.stdout == None and output.stderr == None:
            parsed_output += "No output produced"
        else:
            parsed_output += f"STDOUT: {output.stdout}"
            parsed_output += f"STDERR: {output.stderr}"
        return parsed_output
    except Exception as e:
        return f"Error: executing Python file: {e}"

schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Executes a Python file with optional arguments and returns its output",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="Path to the Python file to execute, relative to the working directory",
            ),
            "args": types.Schema(
                type=types.Type.ARRAY,
                description="Optional list of command-line arguments to pass to the Python file",
                items=types.Schema(type=types.Type.STRING),
            ),
        },
        required=["file_path"],
    ),
)
