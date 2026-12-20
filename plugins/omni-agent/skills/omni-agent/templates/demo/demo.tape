# Terminal demo for CLI tools, recorded with vhs (https://github.com/charmbracelet/vhs).
# Copy to <project>/docs/media/demo.tape, edit the commands, then from the project root:
#   vhs docs/media/demo.tape
#   python scripts/record_demo.py --from-video docs/media/demo.mp4     # hero GIF, poster, social card, report
# Keep the whole tape 60 to 90 s. Commands must be real and their output real: never echo a pretend result.
# Never show a key: load secrets in the Hide block (or before running vhs), not on screen.

Output docs/media/demo.mp4

Set Shell "bash"
Set FontSize 22
Set Width 1280
Set Height 720
Set Padding 24
Set TypingSpeed 45ms
Set Theme "Dracula"

Hide
Type "source .venv/bin/activate && clear"
Enter
Show

Type "# <tool name>: <one-line pitch>"
Sleep 1.5s
Enter

Type "<tool> --help"
Sleep 500ms
Enter
Sleep 4s

Type "<tool> <main command> samples/<input file>"
Sleep 500ms
Enter
Sleep 8s

Type "<tool> <second feature> --format table"
Sleep 500ms
Enter
Sleep 8s

Sleep 3s
