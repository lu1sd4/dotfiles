# set path

# user scripts
export PATH="$HOME/.local/bin:$PATH"

# set zsh vars
export HISTFILE=~/.zsh_history
export HISTSIZE=10000
export SAVEHIST=10000
export ZSH_AUTOSUGGEST_HIGHLIGHT_STYLE="fg=#808080"
export ZSH_AUTOSUGGEST_STRATEGY=(history completion)

# set programs
export EDITOR='codium'
export TERMINAL='alacritty'
export TERMCMD='alacritty'
export READER='sioyek'
export FILE='ranger'
export BROWSER='firefox'

# ssh agent
export SSH_AUTH_SOCK=$XDG_RUNTIME_DIR/ssh-agent.socket
