-- Fictional fixture. One row per outlet, with 0 for an unrated listing.
CREATE TABLE outlets (
    outlet_id INTEGER PRIMARY KEY,
    country TEXT NOT NULL,
    city TEXT NOT NULL,
    cuisine TEXT NOT NULL,
    rating REAL NOT NULL CHECK (rating BETWEEN 0 AND 5),
    delivery INTEGER NOT NULL CHECK (delivery IN (0, 1))
);
INSERT INTO outlets VALUES
(1,'India','Delhi','North Indian',4.4,1),
(2,'India','Delhi','Cafe',0,1),
(3,'India','Delhi','Cafe',3.6,0),
(4,'India','Mumbai','Indian',4.0,1),
(5,'India','Mumbai','Italian',4.8,1),
(6,'UAE','Dubai','Lebanese',4.3,1),
(7,'UAE','Dubai','Indian',4.1,1),
(8,'UAE','Abu Dhabi','Cafe',3.9,0),
(9,'UAE','Abu Dhabi','Italian',4.5,0),
(10,'UK','London','Indian',4.6,1),
(11,'UK','London','Cafe',4.2,0),
(12,'UK','Bristol','British',0,0),
(13,'Australia','Sydney','Thai',3.8,1),
(14,'Australia','Sydney','Cafe',4.2,0),
(15,'Australia','Melbourne','Italian',4.9,0),
(16,'Australia','Melbourne','Cafe',4.3,0);
