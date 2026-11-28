import os
import secrets
from datetime import datetime
from PIL import Image as PILImage
from flask import Blueprint, render_template, url_for, flash, redirect, request, abort, current_app
from flask_login import login_user, current_user, logout_user, login_required
from extensions import db
from models import User, Item, ClaimRequest, Notification
from forms import RegistrationForm, LoginForm, ProfileUpdateForm, ItemForm, ClaimForm

main = Blueprint('main', __name__)

def save_picture(form_picture):
    random_hex = secrets.token_hex(8)
    _, f_ext = os.path.splitext(form_picture.filename)
    picture_fn = random_hex + f_ext
    picture_path = os.path.join(current_app.config['UPLOAD_FOLDER'], picture_fn)

    os.makedirs(current_app.config['UPLOAD_FOLDER'], exist_ok=True)

    output_size = (800, 800)
    img = PILImage.open(form_picture)
    img.thumbnail(output_size)
    img.save(picture_path)

    return picture_fn


@main.route("/")
def index():
    recent_lost = Item.query.filter_by(type='Lost').order_by(Item.created_at.desc()).limit(4).all()
    recent_found = Item.query.filter_by(type='Found').order_by(Item.created_at.desc()).limit(4).all()
    stats = {
        'total_lost': Item.query.filter_by(type='Lost').count(),
        'total_found': Item.query.filter_by(type='Found').count(),
        'resolved': Item.query.filter_by(status='Returned').count()
    }
    return render_template('index.html', recent_lost=recent_lost, recent_found=recent_found, stats=stats)


@main.route("/register", methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('main.dashboard'))
    form = RegistrationForm()
    if form.validate_on_submit():
        user = User(
            username=form.username.data,
            email=form.email.data.lower(),
            full_name=form.full_name.data,
            phone=form.phone.data
        )
        user.set_password(form.password.data)
        db.session.add(user)
        db.session.commit()
        flash('Account created successfully! You can now log in.', 'success')
        return redirect(url_for('main.login'))
    return render_template('register.html', title='Register', form=form)


@main.route("/login", methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('main.dashboard'))
    
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data.lower()).first()
        if user and user.check_password(form.password.data):
            login_user(user)
            flash(f'Welcome back, {user.full_name}!', 'success')
            next_page = request.args.get('next')
            # Explicit return redirect prevents blank responses
            return redirect(next_page) if next_page else redirect(url_for('main.dashboard'))
        else:
            flash('Login unsuccessful. Please check email and password.', 'danger')
            
    return render_template('login.html', title='Login', form=form)


@main.route("/logout")
def logout():
    logout_user()
    flash('You have been logged out.', 'info')
    return redirect(url_for('main.index'))


@main.route("/dashboard")
@login_required
def dashboard():
    user_items = Item.query.filter_by(user_id=current_user.id).order_by(Item.created_at.desc()).all()
    
    # Claims received for items posted by the current user
    received_claims = ClaimRequest.query.join(Item).filter(Item.user_id == current_user.id).all()
    # Claims sent by the current user
    sent_claims = ClaimRequest.query.filter_by(user_id=current_user.id).all()
    
    notifications = Notification.query.filter_by(user_id=current_user.id).order_by(Notification.created_at.desc()).limit(10).all()

    stats = {
        'lost_count': Item.query.filter_by(user_id=current_user.id, type='Lost').count(),
        'found_count': Item.query.filter_by(user_id=current_user.id, type='Found').count(),
        'pending_claims': ClaimRequest.query.join(Item).filter(
            Item.user_id == current_user.id,
            ClaimRequest.status == 'Pending'
        ).count(),
        'resolved_count': Item.query.filter_by(user_id=current_user.id, status='Returned').count()
    }
    
    return render_template('dashboard.html', user_items=user_items, received_claims=received_claims, 
                           sent_claims=sent_claims, stats=stats, notifications=notifications)


@main.route("/profile", methods=['GET', 'POST'])
@login_required
def profile():
    form = ProfileUpdateForm()
    if form.validate_on_submit():
        current_user.username = form.username.data
        current_user.full_name = form.full_name.data
        current_user.email = form.email.data.lower()
        current_user.phone = form.phone.data
        db.session.commit()
        flash('Profile updated successfully!', 'success')
        return redirect(url_for('main.profile'))
    elif request.method == 'GET':
        form.username.data = current_user.username
        form.full_name.data = current_user.full_name
        form.email.data = current_user.email
        form.phone.data = current_user.phone
    return render_template('profile.html', title='Profile', form=form)


@main.route("/report/<string:item_type>", methods=['GET', 'POST'])
@login_required
def report_item(item_type):
    if item_type not in ['lost', 'found']:
        abort(404)
    
    type_str = item_type.capitalize()
    form = ItemForm()
    if form.validate_on_submit():
        image_file = 'default_item.jpg'
        if form.image.data:
            image_file = save_picture(form.image.data)
            
        item = Item(
            title=form.title.data,
            type=type_str,
            category=form.category.data,
            description=form.description.data,
            event_date=form.event_date.data,
            location=form.location.data,
            contact_number=form.contact_number.data,
            image_file=image_file,
            user_id=current_user.id
        )
        db.session.add(item)
        db.session.commit()
        flash(f'{type_str} item report published successfully!', 'success')
        return redirect(url_for('main.items_list', item_type=item_type))
        
    return render_template('report_item.html', title=f'Report {type_str} Item', form=form, item_type=type_str)


@main.route("/items/<string:item_type>")
def items_list(item_type):
    if item_type not in ['lost', 'found']:
        abort(404)
        
    type_str = item_type.capitalize()
    page = request.args.get('page', 1, type=int)
    
    category = request.args.get('category', '')
    location = request.args.get('location', '')
    search_q = request.args.get('q', '')
    status = request.args.get('status', '')

    query = Item.query.filter_by(type=type_str)

    if category:
        query = query.filter(Item.category == category)
    if location:
        query = query.filter(Item.location.ilike(f'%{location}%'))
    if search_q:
        query = query.filter(
            (Item.title.ilike(f'%{search_q}%')) | 
            (Item.description.ilike(f'%{search_q}%'))
        )
    if status:
        query = query.filter(Item.status == status)

    pagination = query.order_by(Item.created_at.desc()).paginate(
        page=page, per_page=current_app.config['ITEMS_PER_PAGE'], error_out=False
    )
    
    return render_template('items_list.html', items=pagination.items, pagination=pagination, 
                           item_type=type_str, category=category, location=location, search_q=search_q, status=status)


@main.route("/item/<int:item_id>", methods=['GET', 'POST'])
def item_detail(item_id):
    item = Item.query.get_or_404(item_id)
    form = ClaimForm()
    
    existing_claim = None
    if current_user.is_authenticated:
        existing_claim = ClaimRequest.query.filter_by(item_id=item.id, user_id=current_user.id).first()

    if form.validate_on_submit():
        if not current_user.is_authenticated:
            flash('Please log in to submit a claim request.', 'warning')
            return redirect(url_for('main.login'))

        if item.user_id == current_user.id:
            flash('You cannot claim an item that you reported yourself.', 'danger')
            return redirect(url_for('main.item_detail', item_id=item.id))

        if existing_claim:
            flash('You have already submitted a claim for this item.', 'info')
            return redirect(url_for('main.item_detail', item_id=item.id))

        claim = ClaimRequest(
            item_id=item.id,
            user_id=current_user.id,
            message=form.message.data
        )
        item.status = 'Claim Pending'
        db.session.add(claim)
        
        # Notify the original reporter
        notif = Notification(
            user_id=item.user_id,
            message=f"New claim request submitted for your item '{item.title}' by {current_user.full_name}."
        )
        db.session.add(notif)
        db.session.commit()

        flash('Your claim request has been submitted to the reporter.', 'success')
        return redirect(url_for('main.item_detail', item_id=item.id))

    return render_template('item_detail.html', item=item, form=form, existing_claim=existing_claim)


@main.route("/item/<int:item_id>/edit", methods=['GET', 'POST'])
@login_required
def edit_item(item_id):
    item = Item.query.get_or_404(item_id)
    if item.user_id != current_user.id and not current_user.is_admin:
        abort(403)

    form = ItemForm()
    if form.validate_on_submit():
        if form.image.data:
            item.image_file = save_picture(form.image.data)
        item.title = form.title.data
        item.category = form.category.data
        item.description = form.description.data
        item.event_date = form.event_date.data
        item.location = form.location.data
        item.contact_number = form.contact_number.data
        db.session.commit()
        flash('Item post updated successfully.', 'success')
        return redirect(url_for('main.item_detail', item_id=item.id))

    elif request.method == 'GET':
        form.title.data = item.title
        form.category.data = item.category
        form.description.data = item.description
        form.event_date.data = item.event_date
        form.location.data = item.location
        form.contact_number.data = item.contact_number

    return render_template('report_item.html', title='Edit Post', form=form, item_type=item.type, is_edit=True)


@main.route("/item/<int:item_id>/delete", methods=['POST'])
@login_required
def delete_item(item_id):
    item = Item.query.get_or_404(item_id)
    if item.user_id != current_user.id and not current_user.is_admin:
        abort(403)

    db.session.delete(item)
    db.session.commit()
    flash('Item post has been deleted.', 'success')
    return redirect(url_for('main.dashboard'))


@main.route("/claims")
@login_required
def claim_requests():
    # Claims on user's posted items
    received_claims = ClaimRequest.query.join(Item).filter(Item.user_id == current_user.id).order_by(ClaimRequest.created_at.desc()).all()
    # Claims made by user
    sent_claims = ClaimRequest.query.filter_by(user_id=current_user.id).order_by(ClaimRequest.created_at.desc()).all()
    return render_template('claim_requests.html', received_claims=received_claims, sent_claims=sent_claims)


@main.route("/claim/<int:claim_id>/action/<string:action>", methods=['POST'])
@login_required
def process_claim(claim_id, action):
    claim = ClaimRequest.query.get_or_404(claim_id)
    if claim.status != 'Pending':
        flash('This claim has already been processed.', 'warning')
        return redirect(url_for('main.claim_requests'))
    
    item = Item.query.get_or_404(claim.item_id)

    if item.user_id != current_user.id and not current_user.is_admin:
        abort(403)

    if action == 'approve':
        claim.status = 'Approved'
        item.status = 'Returned'
        
        # Reject all other pending claims for this item
        other_claims = ClaimRequest.query.filter(ClaimRequest.item_id == item.id, ClaimRequest.id != claim.id).all()
        for o_claim in other_claims:
            o_claim.status = 'Rejected'
            db.session.add(Notification(
                user_id=o_claim.user_id,
                message=f"Your claim for '{item.title}' was rejected because another claim was approved."
            ))

        # Send notification to claim winner
        db.session.add(Notification(
            user_id=claim.user_id,
            message=f"CONGRATULATIONS! Your claim for '{item.title}' has been APPROVED. The item is marked as returned."
        ))

        flash('Claim approved! Item status set to Returned.', 'success')

    elif action == 'reject':
        claim.status = 'Rejected'
        
        # If no active pending claims remain, reset item status to Open
        remaining_pending = ClaimRequest.query.filter(
            ClaimRequest.item_id == item.id, 
            ClaimRequest.id != claim.id, 
            ClaimRequest.status == 'Pending'
        ).count()
        if remaining_pending == 0:
            item.status = 'Open'

        db.session.add(Notification(
            user_id=claim.user_id,
            message=f"Your claim request for '{item.title}' was rejected by the owner."
        ))
        flash('Claim request rejected.', 'info')
    else:
        abort(400)

    db.session.commit()
    return redirect(url_for('main.claim_requests'))


# ==========================================
# ADMIN ROUTES
# ==========================================

@main.route("/admin/dashboard")
@login_required
def admin_dashboard():
    if not current_user.is_admin:
        abort(403)

    stats = {
        'total_users': User.query.count(),
        'total_lost': Item.query.filter_by(type='Lost').count(),
        'total_found': Item.query.filter_by(type='Found').count(),
        'pending_claims': ClaimRequest.query.filter_by(status='Pending').count(),
        'resolved_claims': Item.query.filter_by(status='Returned').count()
    }

    all_items = Item.query.order_by(Item.created_at.desc()).all()
    all_claims = ClaimRequest.query.order_by(ClaimRequest.created_at.desc()).all()

    return render_template('admin/admin_dashboard.html', stats=stats, items=all_items, claims=all_claims)


@main.route("/admin/users")
@login_required
def admin_users():
    if not current_user.is_admin:
        abort(403)
    users = User.query.order_by(User.created_at.desc()).all()
    return render_template('admin/users.html', users=users)


@main.route("/admin/user/<int:user_id>/delete", methods=['POST'])
@login_required
def admin_delete_user(user_id):
    if not current_user.is_admin:
        abort(403)
    user = User.query.get_or_404(user_id)
    if user.id == current_user.id:
        flash('You cannot delete your own admin account!', 'danger')
        return redirect(url_for('main.admin_users'))

    db.session.delete(user)
    db.session.commit()
    flash(f'User {user.username} and all associated posts/claims have been deleted.', 'success')
    return redirect(url_for('main.admin_users'))