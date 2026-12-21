create database StudentDB;
use StudentDB;
create table Students(
rollno int primary key not null,
name varchar(50) not null,
age int not null,
dept varchar(50) not null,
marks int not null
);
insert into Students (rollno,name,age,dept,marks) values
(106,'Prakash',17,'ECE',89);

select * from students;

select name , dept from students;

select * from students where age > 18;

select * from students where dept = 'ECE';

update students set age= 17 where rollno = 105;

delete from students where rollno = 106;

select * from students order by  age asc, name desc;

select distinct dept from students;

select count(*) as totalstudent from students;

select name from students order by marks desc;

select dept ,count(*) as totalstudent from students group by dept;

select avg(marks) as average ,max(marks) as  maximum  , min(marks) as minimum from students ;

select dept from students group by dept having count(*) >=2;

select name from students order by marks desc , rollno asc limit 2;

select name from students where age >=18 and dept = 'AIML';

select name, dept from students where dept in ('IT' ,'ECE');

select name, marks from students where marks <> 92;

select name from students where name like '%i';

select name from students where marks between 80 and 90;

select name from students where dept in ('cse','it','ece');

select name,case
when marks >=40 then 'Pass'
else 'Fail'
end as stat
from students;
