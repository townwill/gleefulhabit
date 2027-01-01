import sys
s=open(sys.argv[1]).read()
def r(a,b,n=1):
    global s;assert s.count(a)==n,(a[:70],s.count(a));s=s.replace(a,b)
r("const TG_LIVE=false","const TG_LIVE=true")
r("const RELEASE_NOTES=[\n","""const RELEASE_NOTES=[
  {id:103,fam:1,d:'Dec 27',t:'The Townsend Gallery is open!',items:['🖼️ Grandpa cleared out the back room. Tap The Townsend Gallery on the Shed tab to go in.','🃏 Meet Townsend Classics 2026: 144 base cards, plus Sketches, Comet Shot, autographs, and Superfractors there is only one of.','🎟️ You need tickets to get boxes. You start with 10, and a new one comes every hour from 6am to 6pm. Hourly tickets go away at midnight, so use them the same day.','🎁 Your first Mega Box is free!','⭐ 12 base cards are short prints, so they are harder to find. The card guide shows who they are.','🖐️ Rip the packs, sleeve your hits, grade them, hang your favorites on the wall, and trade with each other.']},
""")
r("function notesModal(list,fresh){list=list||RELEASE_NOTES;","const noteOk=n=>!n.fam||!!(window.TG&&TG.show()); // fam: only for Will and Colton\nfunction notesModal(list,fresh){list=list||RELEASE_NOTES.filter(noteOk);")
r("function notesCheck(){const top=RELEASE_NOTES[0].id,","function notesCheck(){const all=RELEASE_NOTES.filter(noteOk),top=all[0].id,")
r("const list=seen?RELEASE_NOTES.filter(n=>n.id>seen):RELEASE_NOTES.slice(0,1);","const list=seen?all.filter(n=>n.id>seen):all.slice(0,1);")
open(sys.argv[2],'w').write(s)
