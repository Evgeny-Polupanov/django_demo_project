class UsersService:
    def show_notification(self, data: tuple[int, str]):
        user_id, content = data
        print("User with ID of %s published the following post: %s" % (user_id, content))
