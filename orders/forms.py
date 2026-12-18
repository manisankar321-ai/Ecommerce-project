from django import forms


class CheckoutForm(forms.Form):
    """Customer shipping and contact details required to place an order."""

    customer_name = forms.CharField(max_length=150, label="Full Name")
    customer_email = forms.EmailField(label="Email Address")
    shipping_address = forms.CharField(
        label="Shipping Address",
        widget=forms.Textarea(attrs={"rows": 3}),
    )

