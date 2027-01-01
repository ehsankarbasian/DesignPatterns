"""
Authentication dialog Mediator example.

Components never talk to each other; they only notify the dialog,
which decides how the whole UI reacts.
"""

from abc import ABC, abstractmethod


class MediatorInterface(ABC):
    """Mediator interface: components notify events through this method."""

    @abstractmethod
    def notify(self, sender: "Component", event: str) -> None:
        pass


class AbstractComponent:
    """Base UI component. Holds only a reference to the mediator."""

    def __init__(self, dialog: MediatorInterface) -> None:
        self.dialog = dialog
        self.visible = True
        self.enabled = True

    def click(self) -> None:
        self.dialog.notify(self, "click")

    def keypress(self) -> None:
        self.dialog.notify(self, "keypress")


class Button(AbstractComponent):
    """Push button; the click action is inherited from Component."""


class Textbox(AbstractComponent):
    """Text field; typing sets the text and notifies a keypress."""

    def __init__(self, dialog: MediatorInterface) -> None:
        super().__init__(dialog)
        self.text = ""

    def write(self, text: str) -> None:
        self.text = text
        self.keypress()


class Checkbox(AbstractComponent):
    """Checkbox; checking toggles its state and notifies the mediator."""

    def __init__(self, dialog: MediatorInterface) -> None:
        super().__init__(dialog)
        self.checked = False

    def check(self) -> None:
        self.checked = not self.checked
        self.dialog.notify(self, "check")


# Concrete Mediator
class AuthenticationDialog(MediatorInterface):
    """
    Concrete mediator: the authentication dialog itself.

    Owns every component and all the logic of how they collaborate,
    untangling the connections that would otherwise exist between them.
    """

    def __init__(self) -> None:
        self.title = ""
        self.login_or_register = Checkbox(self)
        self.login_username = Textbox(self)
        self.login_password = Textbox(self)
        self.registration_username = Textbox(self)
        self.registration_password = Textbox(self)
        self.registration_email = Textbox(self)
        self.ok_button = Button(self)
        self.cancel_button = Button(self)
        self.remember_me = Checkbox(self)

        self.login_or_register.checked = True
        self.switch_to_login()

    def switch_to_login(self) -> None:
        self.title = "Log in"
        self.login_username.visible = True
        self.login_password.visible = True
        self.registration_username.visible = False
        self.registration_password.visible = False
        self.registration_email.visible = False

    def switch_to_register(self) -> None:
        self.title = "Register"
        self.login_username.visible = False
        self.login_password.visible = False
        self.registration_username.visible = True
        self.registration_password.visible = True
        self.registration_email.visible = True

    def try_login(self) -> None:
        # Try to find a user using the login credentials.
        if not self.login_username.text or not self.login_password.text:
            print("Error: user not found.")
        else:
            print(f"Logged in as '{self.login_username.text}'.")

    def register(self) -> None:
        # Create a user account from the registration fields, then log in.
        print(
            f"Registered '{self.registration_username.text}'"
            f" ({self.registration_email.text}) and logged in."
        )

    def notify(self, sender: AbstractComponent, event: str) -> None:
        # Decide, based on who sent the event, what should happen next.
        if sender is self.login_or_register and event == "check":
            if self.login_or_register.checked:
                self.switch_to_login()
            else:
                self.switch_to_register()
            print(f"Switched to: {self.title}")

        elif sender is self.ok_button and event == "click":
            if self.login_or_register.checked:
                self.try_login()
            else:
                self.register()

        elif sender is self.cancel_button and event == "click":
            print("Dialog cancelled.")


if __name__ == "__main__":

    dialog = AuthenticationDialog()

    # Login mode: submit with empty fields, then with credentials.
    dialog.ok_button.click()
    dialog.login_username.write("ehsan")
    dialog.login_password.write("s3cret")
    dialog.ok_button.click()

    # Toggle the checkbox: the mediator swaps the visible form.
    dialog.login_or_register.check()

    # Registration mode: fill the fields and submit.
    dialog.registration_username.write("ehsan")
    dialog.registration_password.write("n3w-p4ss")
    dialog.registration_email.write("ehsan@example.com")
    dialog.ok_button.click()

    dialog.cancel_button.click()
