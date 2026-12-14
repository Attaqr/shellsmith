# ShellSmith zsh plugin: pick a command in the TUI and insert it into
# the command line.

: ${SHELLSMITH_DIR:="/home/kali/Desktop/shellsmith"}
: ${SHELLSMITH_PYTHON:="$SHELLSMITH_DIR/layout/venv/bin/python"}
: ${SHELLSMITH_MAIN:="$SHELLSMITH_DIR/main.py"}

shellsmith-widget() {
  local tmp result rc

  if [[ ! -x $SHELLSMITH_PYTHON || ! -f $SHELLSMITH_MAIN ]]; then
    zle -M "shellsmith: check SHELLSMITH_PYTHON / SHELLSMITH_MAIN paths"
    return 1
  fi

  tmp=$(mktemp) || return 1
  zle -I
  (cd "$SHELLSMITH_DIR" && "$SHELLSMITH_PYTHON" "$SHELLSMITH_MAIN" "$tmp" </dev/tty)
  rc=$?

  if (( rc != 0 )); then
    rm -f "$tmp"
    zle -M "shellsmith: exited with code $rc (run main.py manually to see the error)"
    return 1
  fi

  result=$(<"$tmp")
  rm -f "$tmp"

  if [[ -n $result ]]; then
    LBUFFER+=$result
  fi
  zle reset-prompt
}

zle -N shellsmith-widget
bindkey -M emacs '^@' shellsmith-widget
bindkey -M viins '^@' shellsmith-widget
