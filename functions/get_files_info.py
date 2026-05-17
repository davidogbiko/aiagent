import os
from google.genai import types


def get_files_info(working_directory, directory="."):
    wd = os.path.abspath(working_directory)
    fd = os.path.normpath(os.path.join(wd, directory))
    valid_dir = os.path.commonpath([wd, fd]) == wd
    if not valid_dir:
        return f'Error: Cannot list "{directory}" as it is outside the permitted working directory'
    if not os.path.isdir(fd):
        return f'Error: "{directory}" is not a directory'

    files = []

    for file in os.listdir(fd):
        file_path = os.path.join(fd, file)
        size = os.path.getsize(file_path)
        is_dir = os.path.isdir(file_path)
        files.append(f"- {file}: file_size={size} bytes, is_dir={is_dir}")

    return "\n".join(files)

schema_get_files_info = types.FunctionDeclaration(
    name="get_files_info",
    description="Lists files in a specified directory relative to the working directory, providing file size and directory status",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "directory": types.Schema(
                type=types.Type.STRING,
                description="Directory path to list files from, relative to the working directory (default is the working directory itself)",
            ),
        },
    ),
)
