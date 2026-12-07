from flask import Flask, render_template, request, redirect, session
from datetime import datetime, timedelta
from database import db

PRICES = {
    "monthly": 12,
    "yearly": 120
}

def registerMembership(app: Flask):
    @app.context_processor
    def headerPlan():
        if 'user_id' in session and db.getMembership(session['user_id']):
            return {"header_plan": "plus"}
        return {"header_plan": "free"}

    @app.route("/membership")
    def membershipPage():
        membership = None
        if 'user_id' in session:
            membership = db.getMembership(session['user_id'])

        return render_template(
            "membership.html",
            username=session.get('username', 'Guest'),
            membership=membership,
            prices=PRICES
        )

    @app.route("/membership/checkout", methods=['GET', 'POST'])
    def checkout():
        if 'user_id' not in session:
            return redirect('/login')

        userID = session['user_id']

        if db.getMembership(userID):
            return redirect('/membership/manage')

        billing = request.args.get("billing", "monthly")
        if billing not in PRICES:
            billing = "monthly"

        if billing == "yearly":
            renewsOn = datetime.now() + timedelta(days=365)
        else:
            renewsOn = datetime.now() + timedelta(days=30)

        user = db.getUser(user_id=userID)

        if request.method == 'GET':
            return render_template(
                "checkout.html",
                username=session.get('username', 'Guest'),
                user=user,
                billing=billing,
                price=PRICES[billing],
                renews_on=renewsOn.strftime("%d %B %Y")
            )

        cardNumber = request.form.get("card_number", "").replace(" ", "")
        expiry = request.form.get("expiry", "")
        cvc = request.form.get("cvc", "")

        error = None
        if not request.form.get("full_name"):
            error = "Please enter your full name."
        elif not cardNumber.isdigit() or len(cardNumber) != 16:
            error = "Card number should be 16 digits."
        elif "/" not in expiry:
            error = "Expiry date should look like MM/YY."
        elif not cvc.isdigit() or len(cvc) != 3:
            error = "Security code should be 3 digits."
        elif not request.form.get("agree_terms"):
            error = "Please agree to the membership terms."

        if error:
            return render_template(
                "checkout.html",
                username=session.get('username', 'Guest'),
                user=user,
                billing=billing,
                price=PRICES[billing],
                renews_on=renewsOn.strftime("%d %B %Y"),
                error=error
            )

        db.addMembership(
            userID,
            billing,
            cardNumber[-4:],
            expiry.replace(" ", ""),
            renewsOn.strftime("%d %B %Y"),
            f"£{PRICES[billing]}.00"
        )

        return redirect('/membership/manage')

    @app.route("/membership/manage")
    def manageMembership():
        if 'user_id' not in session:
            return redirect('/login')

        membership = db.getMembership(session['user_id'])
        if membership is None:
            return redirect('/membership')

        return render_template(
            "manage_membership.html",
            username=session.get('username', 'Guest'),
            membership=membership,
            price=PRICES[membership['billing']],
            payments=db.getPayments(session['user_id'])
        )

    @app.route("/membership/autorenew", methods=['POST'])
    def toggleAutoRenew():
        if 'user_id' not in session:
            return redirect('/login')

        db.toggleAutoRenew(session['user_id'])
        return redirect('/membership/manage')

    @app.route("/membership/cancel", methods=['POST'])
    def cancelMembership():
        if 'user_id' not in session:
            return redirect('/login')

        db.cancelMembership(session['user_id'])
        return redirect('/membership')
