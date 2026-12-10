from flask import Flask, redirect, render_template, request, url_for

app = Flask(__name__)


class User:
    def __init__(self, user_id, nickname, password):
        self.user_id = user_id
        self.nickname = nickname
        self.password = password
        self.friends = []


users = {

}


@app.errorhandler(404)
def error(e):
    return redirect('/')


@app.route('/')
def homepage():
    return render_template('home_page.html')


@app.route('/signup', methods=['GET', 'POST'])
def signup():
    user_id = request.values.get('id') if 'id' in request.values else request.values.get('user_id')
    nickname = request.values.get('nickname')
    password = request.values.get('password')
    if not user_id or not user_id.strip() or not password or not password.strip():
        return render_template('home_page.html',
                               error='ID and password cannot be empty or just spaces')
    if not nickname or not nickname.strip():
        return render_template('home_page.html',
                               error='Nickname cannot be empty or just spaces')
    if user_id in users:
        return render_template('home_page.html',
                               error='This ID is already taken, please try another ID')
    if any(user.nickname == nickname for user in users.values()):
        return render_template('home_page.html',
                               error='This nickname is already taken, please try another nickname')

    new_user = User(user_id, nickname, password)
    users[user_id] = new_user
    return redirect(url_for('login', user_id=user_id, password=password))


@app.route('/login', methods=['GET', 'POST'])
def login_form():
    user_id = request.values.get('id') if 'id' in request.values else request.values.get('user_id')
    password = request.values.get('password')
    if not user_id or not user_id.strip() or not password or not password.strip():
        return render_template('home_page.html',
                               error='Please enter your ID and password')
    return redirect(url_for('login', user_id=user_id, password=password))


@app.route('/<string:user_id>/<string:password>')
def login(user_id, password):
    remove_friend = request.args.get('remove')
    error = None
    if user_id in users:
        current_user = users[user_id]
        if current_user.password == password:
            if 'add' in request.args:
                add_friend = (request.args.get('add') or '').strip()
                if not add_friend:
                    error = 'Please enter a friend ID or nickname'
                elif add_friend == current_user.user_id or add_friend == current_user.nickname:
                    error = 'You cannot add yourself as a friend'
                else:
                    target_user = users.get(add_friend) or next(
                        (u for u in users.values() if u.nickname == add_friend), None
                    )
                    if target_user is None:
                        error = 'This user is not registered in the system'
                    elif target_user.nickname in current_user.friends or target_user.user_id in current_user.friends:
                        error = 'This user is already in your friends list'
                    else:
                        current_user.friends.append(add_friend)
            if remove_friend and remove_friend in current_user.friends:
                current_user.friends.remove(remove_friend)
            return render_template('user_page.html', user=current_user, error=error)
        else:
            return render_template('home_page.html',
                                   error='incorrect details')
    else:
        return render_template('home_page.html',
                               error='incorrect details')


if __name__ == "__main__":
    app.run(debug=True)
