import sys
import os


def main():
    # You can use print statements as follows for debugging, they'll be visible when running tests.
    print("Logs from your program will appear here!", file=sys.stderr)

    
    command = sys.argv[1]
    command_parts = command.split(" ")
    print(command_parts)
    print(f"Command received: {command}")
    if command == "init":
        os.mkdir(".git")
        os.mkdir(".git/objects")
        os.mkdir(".git/refs")
        with open(".git/HEAD", "w") as f:
            f.write("ref: refs/heads/main\n")
        print("Initialized git directory")
    elif len(command_parts) == 4:
        if command_parts[1] == 'cat-file' and command_parts[2] == '-p':
            os.chdir(f".git/objects/{command_parts[3][0:2]}")
            with open(command_parts[3][2:], "r") as f:
                text = f.read()
                text = text.split("\0")[1]
                print(text)
    else:
        raise RuntimeError(f"Unknown command #{command}")


if __name__ == "__main__":
    main()
