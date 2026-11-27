setopt auto_cd
autoload -Uz compinit
compinit

#source /usr/share/zsh/plugins/zsh-autocomplete/zsh-autocomplete.plugin.zsh
source /usr/share/zsh/plugins/zsh-autosuggestions/zsh-autosuggestions.zsh

fpath=(/usr/share/zsh/site-functions $fpath)

# zstyle ':completion:*:' group-order \
  # options executables directories suffix-aliases aliases functions builtins reserved-words

# zstyle ':autocomplete:*' default-context history-incremental-search-backward

# bindkey              '^I' menu-select
# bindkey "$terminfo[kcbt]" menu-select

# bindkey -M menuselect '^M' .accept-line
