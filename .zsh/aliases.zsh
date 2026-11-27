alias ls="exa --icons --group-directories-first"
alias la="exa -a --icons --group-directories-first"
alias ll="exa -l -a --icons --header --git --group-directories-first"
alias tree="exa -a --icons --tree --group-directories-first"
alias bat="bat --theme base16"
alias grep="grep --color=auto"
alias ip="ip -color=auto"
alias vim="nvim"
alias o="open"
alias error='journalctl -b -p err'
alias pacman-fzf-local="pacman -Qq | fzf --preview 'pacman -Qil {}' --layout=reverse --bind 'enter:execute(pacman -Qil {} | less)'"
alias pacman-fzf-remote="pacman -Slq | fzf --preview 'pacman -Si {}' --layout=reverse"
alias yeet='sudo pacman -Rns'
alias y='xclip -i -selection clipboard'
alias p='xclip -o -selection clipboard'
alias reflect='sudo reflector --country France,Germany,Netherlands,Belgium,Switzerland --protocol https --age 12 --latest 25 --sort rate --number 10 --threads 8 --verbose --save /etc/pacman.d/mirrorlist && cat /etc/pacman.d/mirrorlist'
