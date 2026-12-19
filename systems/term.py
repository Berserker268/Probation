"""Academic rules and fictional question generation. No graphics or network state."""
from dataclasses import dataclass, field
from random import Random

COURSES=("ART","MATH")
EXAMS=("QUIZ ONE","QUIZ TWO","MIDTERM","FINAL")
WEIGHTS=(10,10,25,40)
ASSIGNMENT=15
PASS=50
GRADE_SCALE=4
LESSON=80
BREAK=100
DURATION=150
DETENTION=5
COUNT=20
DAY=(("CLASS",0,LESSON),("CLASS",1,LESSON),("BREAK",0,BREAK),
     ("EXAM",0,DURATION),("EXAM",1,DURATION))


@dataclass
class Record:
    total:int=0
    official:int=0
    learned:int=0
    served:int=0
    failed:bool=False
    submitted:bool=False
    scores:list=field(default_factory=list)

    def attend(self,present):
        self.total+=1
        self.official+=int(present)
        self.learned+=int(present)

    def eligible(self):
        rate=100*self.official/max(1,self.total)
        if rate<30:
            self.failed=True
        bans=0 if rate>=70 else 1 if rate>=50 else 2
        if self.failed:
            return False
        if self.served<bans:
            self.served+=1
            return False
        return True

    def grade(self):
        if self.failed:
            return 0
        return ASSIGNMENT*self.submitted+sum(w*s/COUNT for w,s in zip(WEIGHTS,self.scores))


def question(day,course,i):
    rng=Random(1000*day+100*course+i)
    if course==0:
        symbol=("SUN","MOON","LEAF","STAR","WAVE")[i%5]
        prompt=f"WHICH INK FOR {symbol} POSTER {i+1}"
        choices=rng.sample(["AMBER","TEAL","ROSE","NAVY","LIME","GOLD"],3)
        key=rng.randrange(3)
    else:
        a,b=rng.randint(12,80),rng.randint(2,19)
        prompt=f"{a} + {b}"
        choices=[str(a+b),str(a+b+1),str(a+b-2)]
        rng.shuffle(choices)
        key=choices.index(str(a+b))
    return prompt,choices,key


class Paper:
    def __init__(self,record,seat,day,course):
        self.open=record.eligible()
        self.questions=[question(day,course,i) for i in range(COUNT)]
        n=10*record.learned//max(1,record.total)
        self.known={(4*seat+i)%16 for i in range(n)} if self.open else set()
        self.answers={}
        self.index=0
        self.seated=False
        self.done=False
        self.books=set()

    def score(self):
        return sum(self.questions[i][2]==answer for i,answer in self.answers.items())

    def reveal(self,side):
        self.books.add(side)
        self.known.update(range(11+int(side>0),COUNT,2))

    def key(self,k):
        if not self.seated or self.done:
            return
        if k in ("1","2","3"):
            self.answers[self.index]=int(k)-1
            self.index=min(COUNT-1,self.index+1)
        elif k in ("q","r"):
            self.index=(self.index+(1 if k=="r" else -1))%COUNT
        elif k=="x":
            self.done=True
            self.seated=False
