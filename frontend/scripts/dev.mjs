import {spawn} from 'node:child_process';const p=spawn('npx',['vite','--host','127.0.0.1'],{stdio:'inherit'});p.on('exit',code=>process.exit(code||0));
