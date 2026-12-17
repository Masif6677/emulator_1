@echo off
call run.bat --vfs vfs_samples\minimal --script scripts\startup_stage3.sh
call run.bat --vfs vfs_samples\nested --script scripts\startup_stage3.sh
