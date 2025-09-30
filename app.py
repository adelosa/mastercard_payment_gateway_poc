import uuid
from http.client import responses

import flask
import requests
from flask import Flask, render_template, request, session, redirect
from jinja2_fragments.flask import render_block

import config

app = Flask(__name__)
app.config['SECRET_KEY'] = config.SECRET_KEY


@app.route('/')
def root():
    return redirect(flask.url_for("hosted_session"))


@app.route('/hostedSession')
def hosted_session():
    session_request = requests.post(
        f'{config.GATEWAY_PREFIX}/api/rest/version/100/merchant/{config.MERCHANT_ID}/session',
        auth=(config.API_USERNAME, config.API_PASSWORD)
    )
    if not session_request.ok:
        return "Bad response retrieving session", 500

    session_id = session_request.json()["session"]["id"]
    print(session_id)

    context = {
        "gateway_prefix": config.GATEWAY_PREFIX,
        "merchant_id": config.MERCHANT_ID,
        "session_id": session_id,
        "debug_output": session_request.json()
    }
    # clear the session and add the context variables
    session.clear()
    session.update(context)
    return render_template('hostedSession.j2', context=context)


@app.route('/hostedCheckoutReturn')
def hosted_checkout_return():
    print(request.headers)
    print(request.data)
    return "OK", 200

@app.route('/hostedCheckout')
def hosted_checkout():

    order_id = uuid.uuid4()
    session_request_body = {
        "apiOperation": "INITIATE_CHECKOUT",
        "interaction": {
            "operation": "VERIFY",
            "displayControl": {
                "billingAddress": "HIDE",
                "customerEmail": "HIDE",
                "shipping": "HIDE",
            },
            "merchant": {
                "name": config.MERCHANT_ID
            },
            "returnUrl": "http://localhost:5000/hostedCheckoutReturn",
        },
        "order": {
            "currency": "AUD",
            "id": str(order_id),
            "amount": "0.00",
            "description": "Setup DD",
        },
        "transaction": {
            "source": "MOTO"
        }
    }

    session_response = requests.post(
        f'{config.GATEWAY_PREFIX}/api/rest/version/100/merchant/{config.MERCHANT_ID}/session',
        auth=(config.API_USERNAME, config.API_PASSWORD),
        json=session_request_body
    )
    if not session_response.ok:
        print(session_response.json())
        return "Bad response retrieving session", 500

    session_id = session_response.json()["session"]["id"]
    print(session_response.json())
    print(session_id)

    context = {
        "gateway_prefix": config.GATEWAY_PREFIX,
        "merchant_id": config.MERCHANT_ID,
        "session_id": session_id,
        "order_id": order_id,
        "debug_output": session_response.json()
    }
    # clear the session and add the context variables
    session.clear()
    session.update(context)
    return render_template('hostedCheckout.j2', context=context)


@app.route('/cardVerify', methods=['POST'])
def post_card_verify():
    order_id = uuid.uuid4()
    tran_id = uuid.uuid4()
    agreement_id = config.MERCHANT_ID + '-' + str(uuid.uuid4())
    session_id = request.form.get('sessionId')

    verify_body = {
        "apiOperation": "VERIFY",
        "order": {
            "amount": 0,
            "currency": "AUD"
        },
        "transaction": {
            "source": "INTERNET"
        },
        "sourceOfFunds": {
            "type": "CARD",
            "provided": {
                "card": {
                    "storedOnFile": "TO_BE_STORED"
                }
            }
        },
        "agreement": {
            "id": agreement_id,
            "type": "RECURRING",
            "amountVariability": "VARIABLE",
            "paymentFrequency": "MONTHLY"
        },
        "session": {
            "id": session_id
        }
    }
    verify_response = requests.put(
        f'{config.GATEWAY_PREFIX}/api/rest/version/100/merchant/{config.MERCHANT_ID}/order/{order_id}/transaction/{tran_id}',
        auth=(config.API_USERNAME, config.API_PASSWORD),
        json=verify_body
    )
    print(f"{verify_response.status_code=}")

    context = {
        "gateway_prefix": config.GATEWAY_PREFIX,
        "merchant_id": config.MERCHANT_ID,
        "session_id": session_id,
        "agreement_id": agreement_id,
        "debug_output": verify_response.json()
    }
    session.update(context)
    return render_block('hostedSession.j2', block_name="action_buttons", context=context)


@app.route('/cardCreateToken', methods=['POST'])
def post_card_create_token():
    session_id = request.form.get('sessionId')

    body_content = {
        "session": {
            "id": session_id
        }
    }

    create_token_response = requests.post(
        f'{config.GATEWAY_PREFIX}/api/rest/version/100/merchant/{config.MERCHANT_ID}/token',
        auth=(config.API_USERNAME, config.API_PASSWORD),
        json=body_content
    )
    print(f"{create_token_response.status_code=}")

    context = {
        "gateway_prefix": config.GATEWAY_PREFIX,
        "merchant_id": config.MERCHANT_ID,
        "session_id": session_id,
        "token_id": create_token_response.json().get('token'),
        "agreement_id": session.get('agreement_id'),
        "debug_output": create_token_response.json()
    }
    session.update(context)
    print(f"{session=}")
    return render_block('hostedSession.j2', block_name="action_buttons", context=context)


@app.route('/cardPay', methods=['POST'])
def post_card_pay():
    order_id = uuid.uuid4()
    tran_id = uuid.uuid4()
    agreement_id = request.form.get('agreementId')
    token_id = request.form.get('tokenId')

    pay_body = {
        "apiOperation": "PAY",
        "order": {
            "amount": "1.00",
            "currency": "AUD"
        },
        "transaction": {
            "source": "MERCHANT"
        },
        "sourceOfFunds": {
            "type": "SCHEME_TOKEN",
            "token": token_id,
            "provided": {
                "card": {
                    "storedOnFile": "STORED"
                }
            }
        },
        "agreement": {
            "id": agreement_id,
        }
    }
    pay_response = requests.put(
        f'{config.GATEWAY_PREFIX}/api/rest/version/100/merchant/{config.MERCHANT_ID}/order/{order_id}/transaction/{tran_id}',
        auth=(config.API_USERNAME, config.API_PASSWORD),
        json=pay_body
    )
    context = {
        "debug_output": pay_response.json()
    }
    session.update(context)
    return render_block('hostedSession.j2', block_name="action_buttons", context=context)


if __name__ == '__main__':
    app.run(debug=True, port=5000)
