from functions.get_files_info import get_files_info


def print_result(directory, result):
    label = "current directory" if directory == "." else f"'{directory}' directory"
    print(f"Result for {label}:")
    for line in result.splitlines():
        print(f"  {line}")
    print()


cases = [(".", "."), ("pkg", "pkg"), ("/bin", "/bin"), ("../", "../")]

for label_dir, dir_arg in cases:
    print(f'get_files_info("calculator", "{label_dir}"):')
    result = get_files_info("calculator", dir_arg)
    print_result(dir_arg, result)
