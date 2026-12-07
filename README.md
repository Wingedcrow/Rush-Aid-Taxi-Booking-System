# Rush-Aid-Taxi-Booking-System
A medical taxi booking system centered on assisting customers travelling between medical facilities .Developed using Python, CustomTkinter and SQLite.

Below will be the temporary README, as it will be built up further once the application has been reviewed. 

## How to run the application

1. Make sure Python is installed on your computer.
2. Extract the project ZIP file and open the Rush Aid project folder in Visual Studio Code.
3. Open a terminal within the project folder and install the required libraries using:
```
python -m pip install -r requirements.txt
```

4. Run the `main.py` file, or enter the following in the terminal:

```
python main.py
```

The SQLite database is already included in the Database folder, so there is no need to create a new database.

## Loggin in 

I have included the following accounts for testing the application as currently the passwords are hashed:

| Account | Username | Password |
| --- | --- | --- |
| Customer | renee.williams | Customer123 |
| Administrator | anna.joseph | Admin123 |
| Driver | marlon.charles | Driver123 |

For the sake of convenience, `main_customer.py`, `main_admin.py` and `main_driver.py` can be used to start the application and automatically put account details into the login boxes. You will still need to click Log in. 

## Using the application

Customers: 
Select Book a Trip, choose the pickup and destination locations along with a future date and time, then click Request Trip. 
The booking can be viewed under Pending in My Trips. 
A trip can be cancelled at least two hours before pickup, provided it has not started.
New customer accounts can also be created from the login screen.

Administrator: 
Select a booking under Pending Bookings and choose a driver from the dropdown.
If a driver is considered suitable and has no scheduling conflicts, the Assign button will be enabled.
Assigned bookings can be viewed under All Bookings.

Driver: 
Select an assigned trip under My Trips and open Trip Details.
From there, you can confirm the booking, start the trip and mark it as completed.
Once the driver confirms the booking, the customer can view the trip under Accepted.
The driver is the only person who can change a trip to completed, but going through the sequence. 

## A few things to note

- For testing purposes, drivers can start confirmed trips before the scheduled pick up time. This allows the full booking process to be demonstrated without waiting.
- To test overlapping bookings, simply create two trips with the same pickup date and time and attempt to assign the same driver to both.
- Some features did not make it into the GUI due to time constraints. 
