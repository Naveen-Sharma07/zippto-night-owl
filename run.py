import duckdb
c=duckdb.connect()
c.execute(open('sql/01_clean.sql').read())
for q in open('sql/02_questions.sql').read().split('-- Q')[1:]:
    n,s=q.split('\n',1); print('Q'+n); print(c.sql(s).df().to_string(index=False))
