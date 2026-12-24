#!/bin/bash
# pack the project to the Windows PC, render with Strobe at 30 fps, copy the MP4 back
O=${1:-renders/grok-bot.mp4}; mkdir -p renders
COPYFILE_DISABLE=1 tar --no-xattrs --exclude=ref --exclude=source --exclude=tools --exclude=.hyperframes --exclude=renders -czf - . | ssh win-pc 'cd /d/strobe-jobs/grok-bot && tar xzf -'
ssh win-pc "cd /d/strobe-jobs/grok-bot && strobe render . -o out.mp4 --fps 30 ${2:-} 2>&1 | tail -6" && scp -q win-pc:D:/strobe-jobs/grok-bot/out.mp4 "$O" && ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate,nb_frames,duration,color_space,pix_fmt -of csv=p=0 "$O"
