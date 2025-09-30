# Mastercard Payment Gateway POC

This repo contains some POC work to determine the approach 
for integration to Mastercard payment gateway (MPG).

MPG is a white labeled Payment Gateway service provided by Mastercard to banks.

The integration in this POC uses hosted sessions and hosted checkout to collect card details. 

## Prerequisites

* Python interpreter installed
* Payment Gateway details and credentials 

## How to use

### create config file

You will need access to an MPG based merchant facility.

Make sure you have the following details available:
* Merchant ID
* API Username (merchant.merchantId)
* API Password
* API URL - bank dependant

Create a file called `config.py` in the root of this project
with the following details.
The secret key can be anything you want.

```python
GATEWAY_PREFIX = "https://whitelabelgateway.com"
MERCHANT_ID = "TEST.........201"
API_USERNAME = "merchant.TEST.........201"
API_PASSWORD = "your_password"
SECRET_KEY = "very_SECRET_key"
```

### create a virtualenv

This is optional but strongly advised.

To create a python virtualenv in the venv_dir 

    python -m venv venv_dir

To activate your created virtualenv in the venv_dir

* In *nix - `source venv_dir/bin/activate`
* In Win  - `venv\scripts\activate`

### install python modules

Install the required python modules

    pip install -r requirements.txt

### run the app

To run the app, use the following command

    python app.py

### open the webpage

The app will make the following URL available

* http://127.0.0.1:5000/hostedSession - A demo using hosted session integration
* http://127.0.0.1:5000/hostedCheckout - A demo using hosted checkout integration