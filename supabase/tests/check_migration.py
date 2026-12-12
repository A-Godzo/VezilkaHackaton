import pgserver, psycopg, tempfile, json
srv = pgserver.get_server(tempfile.mkdtemp())
uri = srv.get_uri()
with psycopg.connect(uri, autocommit=True) as c:
    c.execute(open('supabase/tests/supabase_stubs.sql').read())
    c.execute(open('supabase/migrations/0001_init.sql').read())
    print("migration applied; tables:", c.execute("select count(*) from information_schema.tables where table_schema='public'").fetchone()[0])
    u1, u2 = [c.execute("insert into auth.users default values returning id").fetchone()[0] for _ in range(2)]
    pid = c.execute("insert into presentations(user_id,filename,storage_path,file_type,file_size) values (%s,'a.pdf','p','pdf',10) returning id",(u1,)).fetchone()[0]
    qid = c.execute("insert into quizzes(presentation_id,user_id,title,difficulty,question_count) values (%s,%s,'t','easy',3) returning id",(pid,u1)).fetchone()[0]
    try: c.execute("insert into quizzes(presentation_id,user_id,title,difficulty,question_count) values (%s,%s,'t','easy',3)",(pid,u1)); print("FAIL dup quiz")
    except psycopg.errors.UniqueViolation: print("unique quiz per presentation: enforced")
    try: c.execute("insert into quizzes(presentation_id,user_id,title,difficulty,question_count) values (%s,%s,'t','easy',99)",(pid,u1)); print("FAIL range")
    except psycopg.errors.CheckViolation: print("question_count check: enforced")
    a = c.execute("insert into quiz_attempts(quiz_id,user_id) values (%s,%s) returning id",(qid,u1)).fetchone()[0]
    c.execute("update quiz_attempts set completed_at=now(), score=1 where id=%s",(a,))
    try: c.execute("update quiz_attempts set score=5 where id=%s",(a,)); print("FAIL immutable")
    except psycopg.errors.RaiseException: print("completed attempt immutability trigger: works")
    emb = lambda v: "["+",".join(map(str,v))+"]"
    for p, v in ((pid, [1]+[0]*1023), ):
        c.execute("insert into document_chunks(presentation_id,chunk_index,content,embedding) values (%s,0,'x',%s)",(p,emb(v)))
    pid2 = c.execute("insert into presentations(user_id,filename,storage_path,file_type,file_size) values (%s,'b.pdf','q','pdf',10) returning id",(u2,)).fetchone()[0]
    c.execute("insert into document_chunks(presentation_id,chunk_index,content,embedding) values (%s,0,'other',%s)",(pid2,emb([1]+[0]*1023)))
    rows = c.execute("select content from match_document_chunks(%s,%s::vector,5)",(pid,emb([1]+[0]*1023))).fetchall()
    print("scoped vector search returns only own presentation:", rows == [("x",)])
    c.execute("grant usage on schema public, auth to authenticated; grant select,insert,update,delete on all tables in schema public to authenticated; grant select on all tables in schema auth to authenticated")
    c.execute("set role authenticated"); c.execute("select set_config('request.uid', %s, false)",(str(u2),))
    print("RLS: user2 sees user1 presentations:", c.execute("select count(*) from presentations where id=%s",(pid,)).fetchone()[0] == 1)
    print("RLS: user2 sees own:", c.execute("select count(*) from presentations where id=%s",(pid2,)).fetchone()[0] == 1)
    print("RLS: user2 sees user1 chunks:", c.execute("select count(*) from document_chunks where presentation_id=%s",(pid,)).fetchone()[0] != 0)
    c.execute("reset role")
    c.execute("delete from presentations where id=%s",(pid,))
    print("cascade leaves:", [c.execute(f"select count(*) from {t}").fetchone()[0] for t in ("quizzes","quiz_attempts","document_chunks")])
srv.cleanup()
