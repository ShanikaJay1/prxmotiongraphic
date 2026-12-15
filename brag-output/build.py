fav=open('/tmp/claude-0/s/422750595355/scratchpad/fav.txt').read().strip()
open('index.html','w').write(open('template.html').read().replace('FAV',fav))
