use studentdb ;

create table products (
productid int primary key ,
productname varchar(50) not null,
category varchar(50) not null ,
price int not null ,
stock int  not null ,
rating float not null ,
discount int 
);

INSERT INTO Products (ProductID, ProductName, Category, Price, Stock, Rating, Discount)
VALUES 
    (101, 'Samsung Phone', 'Electronics', 25000, 15, 4.5, 10),
    (102, 'Nike Shoes', 'Fashion', 3500, 25, 4.2, 15),
    (103, 'Apple iPhone', 'Electronics', 75000, 8, 4.8, NULL),
    (104, 'Puma T-Shirt', 'Fashion', 1200, 40, 3.9, 20),
    (105, 'Dell Laptop', 'Electronics', 55000, 5, 4.6, 5),
    (106, 'Wooden Chair', 'Furniture', 4500, 12, 4.1, NULL),
    (107, 'Samsung TV', 'Electronics', 42000, 0, 4.3, 12),
    (108, 'Office Table', 'Furniture', 8500, 10, 4.0, 8),
    (109, 'Adidas Shoes', 'Fashion', 5000, 18, 4.7, 10),
    (110, 'HP Laptop', 'Electronics', 48000, 7, 4.4, NULL);

select productname , price  , rating  from products where category in ('Electronics','Fashion') and price between 3000 and 60000 and rating > 4.2 and stock > 0 order by rating desc ;

select productname from products where stock > 0 and category <> 'Furniture' order by price desc limit 3 ;

select min(price) as minimum , max(price) as maximum , round(avg(price),2) as average , sum(stock) as totalstock from products where category = 'Electronics' and  discount is not null;

select productname from products where productname like 'S%' or productname like '%Laptop' and stock > 0;

SET SQL_SAFE_UPDATES = 0;
update products set price = price + price * 0.10 where category = 'Electronics' and rating > 4.4 and (discount is null or discount < 10);
SET SQL_SAFE_UPDATES = 1;

SET SQL_SAFE_UPDATES = 0;
delete from products where stock = 0 or (rating < 4.0 and price < 1500);
SET SQL_SAFE_UPDATES = 1;
