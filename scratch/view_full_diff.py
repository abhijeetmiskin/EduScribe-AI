import difflib

with open('static/index.html.bak', 'r', encoding='utf-8') as f1:
    f1_lines = f1.readlines()
with open('static/index.html', 'r', encoding='utf-8') as f2:
    f2_lines = f2.readlines()

diff = list(difflib.unified_diff(f1_lines, f2_lines, fromfile='static/index.html.bak', tofile='static/index.html', n=3))
with open('scratch/full_diff.txt', 'w', encoding='utf-8') as f:
    f.writelines(diff)
print("Diff written to scratch/full_diff.txt. Lines:", len(diff))
