import difflib

def diff_files(file1, file2):
    with open(file1, 'r', encoding='utf-8') as f1:
        f1_lines = f1.readlines()
    with open(file2, 'r', encoding='utf-8') as f2:
        f2_lines = f2.readlines()
    
    diff = list(difflib.unified_diff(f1_lines, f2_lines, fromfile=file1, tofile=file2, n=1))
    print(f"Diff between {file1} and {file2} (first 40 lines of diff):")
    for line in diff[:40]:
        print(line, end='')

diff_files('static/index.html.bak', 'static/index.html')
diff_files('static/login.html.bak', 'static/login.html')
