#!/usr/bin/env bash
input=$(cat)

model=$(echo "$input" | jq -r '.model.display_name')
dir=$(echo "$input" | jq -r '.workspace.current_dir')
short_dir=$(basename "$dir")

total_in=$(echo "$input" | jq -r '.context_window.total_input_tokens // 0')
total_out=$(echo "$input" | jq -r '.context_window.total_output_tokens // 0')
total=$((total_in + total_out))

if [ "$total" -ge 1000 ]; then
    total_fmt="$(printf '%.1fk' "$(echo "scale=1; $total/1000" | bc)")"
else
    total_fmt="${total}T"
fi

used_pct=$(echo "$input" | jq -r '.context_window.used_percentage // empty')
five=$(echo "$input" | jq -r '.rate_limits.five_hour.used_percentage // empty')
week=$(echo "$input" | jq -r '.rate_limits.seven_day.used_percentage // empty')

out="$model $short_dir $total_fmt"

if [ -n "$used_pct" ] && [ "$used_pct" != "null" ]; then
    out="$out $(printf 'ctx:%.0f%%' "$used_pct")"
fi
if [ -n "$five" ] && [ "$five" != "null" ]; then
    out="$out $(printf '5h:%.0f%%' "$five")"
fi
if [ -n "$week" ] && [ "$week" != "null" ]; then
    out="$out $(printf '7d:%.0f%%' "$week")"
fi

printf '%s\n' "$out"
