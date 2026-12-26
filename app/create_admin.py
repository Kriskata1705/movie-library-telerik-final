from getpass import getpass
from pydantic import ValidationError
from app.database import init_db
from app.errors import UsernameTakenError
from app.models.user import UserRegister
from app.services import auth_service


def main() -> None:
    # Admins are created only from the terminal, never through the API
    init_db()
    try:
        # getpass hides the password while typing
        user = UserRegister(
            username=input("Admin username: "), password=getpass("Password: ")
        )
        auth_service.register(user.username, user.password, role="ADMIN")
    except ValidationError as error:
        for problem in error.errors():
            print(f"{problem['loc'][0]}: {problem['msg']}")
    except UsernameTakenError as error:
        print(error.message)
    else:
        print("Admin created")


if __name__ == "__main__":
    main()