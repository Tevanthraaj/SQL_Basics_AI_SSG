use studentdb;

create table patients (
PatientID int primary key , PatientName varchar(50), Age int  , Disease varchar(150) , BillAmount float , Status varchar(50) , DischargeDate date );

INSERT INTO Patients (PatientID, PatientName, Age, Disease, BillAmount, Status, DischargeDate)
VALUES 
    (201, 'Arun', 25, 'Fever', 5000, 'Paid', '2026-12-10'),
    (202, 'Priya', 45, 'Diabetes', 25000, 'Pending', NULL),
    (203, 'Karthik', 60, 'Heart Disease', 85000, 'Pending', NULL),
    (204, 'Divya', 32, 'Fever', 4500, 'Paid', '2026-12-12'),
    (205, 'Ravi', 55, 'Diabetes', 35000, 'Paid', '2026-12-14'),
    (206, 'Meena', 28, 'Asthma', 12000, 'Pending', NULL),
    (207, 'Suresh', 65, 'Heart Disease', 95000, 'Paid', '2026-12-15'),
    (208, 'Kavya', 19, 'Fever', 3000, 'Pending', NULL),
    (209, 'Rajesh', 48, 'Asthma', 18000, 'Paid', '2026-12-16'),
    (210, 'Anitha', 38, 'Diabetes', 28000, 'Pending', NULL);


select patientname from patients where age between 25 and 60 and disease in ('Diabetes' , 'Asthma') and status = 'Pending' and dischargedate is null;

select patientname as Patient , billamount as Outstanding_Amount from patients order by billamount desc limit 3;

select sum(billamount) as Total_pending_amount  , avg(billamount) as pending_bill_average , max(billamount) as Highest_bill , count(*) as pending_patients from patients where status = 'Pending';

select patientname from patients where patientname like '_a%' and disease not in ('Fever' , 'Asthma') order by age desc ;

set SQL_SAFE_UPDATES = 0;
update patients set billamount = billamount - billamount * 0.15 where age >=60 and status = 'Pending' and dischargedate is null;
set SQL_SAFE_UPDATES = 1;

INSERT INTO Patients (PatientID, PatientName, Age, Disease, BillAmount, Status, DischargeDate)
values (211
,'Nandhini',
42
,'Diabetes',
32000
,'Pending',
NULL);

select patientname from patients where status = 'Pending' order by billamount desc;

