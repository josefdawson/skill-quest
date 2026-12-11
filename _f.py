s=open('public/app.js',encoding='utf-8').read()
needle = "$('quizActionBtn')"
i = 0
count=0
while True:
    i=s.find(needle, i)
    if i==-1: break
    count+=1
    print('--- at', i)
    print(s[i:i+350].encode('ascii','replace').decode())
    i+=1
    if count>6: break
