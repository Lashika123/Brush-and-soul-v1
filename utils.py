import json
import os
import datetime
import hashlib
import logging
from typing import List, Dict, Union, Optional, Any

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# --- Base Directory ---
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# --- File Paths ---
USERS_FILE = "users.json"
ARTWORKS_FILE = "artworks.json"
CART_FILE = "cart.json"
ORDERS_FILE = "orders.json"
BLOGS_FILE = "blogs.json"
PORTFOLIOS_FILE = "portfolios.json"
TUTORIALS_FILE = "tutorials.json"
MATERIALS_FILE = "materials.json"
UPLOADS_DIR = "uploads"

def get_file_path(filename: str) -> str:
    """Return absolute path to file inside BASE_DIR."""
    return os.path.join(BASE_DIR, filename)

# --- JSON Utilities ---
def load_json(filename: str) -> Any:
    """Load and return JSON data from specified filename.
    
    Returns empty list or dict depending on file content if file is empty or on error.
    """
    path = get_file_path(filename)
    if os.path.exists(path):
        try:
            with open(path, "r", encoding="utf-8") as f:
                return json.load(f)
        except (json.JSONDecodeError, IOError) as e:
            logger.error(f"Failed to load {filename} at {path}: {e}")
    # Fallback: return empty list (common default)
    return []

def save_json(filename: str, data: Any) -> None:
    """Save provided data as JSON into filename."""
    path = get_file_path(filename)
    try:
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=4, ensure_ascii=False)
        logger.info(f"Saved data to {path}")
    except IOError as e:
        logger.error(f"Error saving {filename} at {path}: {e}")

# --- Password Hashing ---
def hash_password(password: str) -> str:
    """Return SHA-256 hashed hex digest of the password string."""
    return hashlib.sha256(password.strip().encode("utf-8")).hexdigest()

# --- User Management ---
def register_user(
    username: str, 
    password: str, 
    user_type: str, 
    email: Optional[str] = None
) -> bool:
    username = username.strip()
    password = password.strip()
    email_normalized = email.strip().lower() if email else None

    users = load_json(USERS_FILE)
    for u in users:
        if u.get("username") == username or (email_normalized and u.get("email", "").lower() == email_normalized):
            return False  # Username or email already exists

    new_user = {
        "username": username,
        "password": hash_password(password),
        "user_type": user_type,
        "registration_date": datetime.date.today().isoformat()
    }
    if email_normalized:
        new_user["email"] = email_normalized
    
    users.append(new_user)
    save_json(USERS_FILE, users)
    return True

def authenticate(username: str, password: str) -> Optional[Dict[str, Any]]:
    username = username.strip()
    raw_pw = password.strip()
    hashed_pw = hash_password(raw_pw)

    users = load_json(USERS_FILE)
    for user in users:
        if user.get("username") == username:
            stored_pw = user.get("password", "")
            if stored_pw == hashed_pw:
                return user
            elif stored_pw == raw_pw:
                # Upgrade stored password from plain text to hashed
                user["password"] = hashed_pw
                save_json(USERS_FILE, users)
                return user
            break
    return None

def update_password(email: str, new_password: str) -> bool:
    email_normalized = email.strip().lower()
    users = load_json(USERS_FILE)
    for user in users:
        if user.get("email", "").lower() == email_normalized:
            user["password"] = hash_password(new_password)
            save_json(USERS_FILE, users)
            return True
    return False

def is_valid_password(password: str) -> tuple:
    """Validate password strength."""
    password = password.strip()
    if len(password) < 8:
        return False, "Password must be at least 8 characters."
    if not any(c.isupper() for c in password):
        return False, "Include at least one uppercase letter."
    if not any(c.islower() for c in password):
        return False, "Include at least one lowercase letter."
    if not any(c in "!@#$%^&*()-_+=<>?/\\{}[]|~" for c in password):
        return False, "Include at least one special character."
    return True, ""

def update_user_field(username: str, field: str, value: str) -> bool:
    if not username or not field:
        return False
    users = load_json(USERS_FILE)
    for user in users:
        if user.get("username") == username:
            user[field] = value
            save_json(USERS_FILE, users)
            return True
    return False

def update_bio(username: str, new_bio: str) -> bool:
    return update_user_field(username, "bio", new_bio)

def login_user(username: str, password: str) -> tuple:
    user = authenticate(username, password)
    if user:
        return True, user.get("user_type", "customer")
    return False, None

#------order history--------------
def remove_order_by_id(order_id: int) -> None:
    orders = load_json(ORDERS_FILE)
    orders = [order for order in orders if order.get('order_id') != order_id]
    save_json(ORDERS_FILE, orders)


# --- Artwork Management ---
def get_new_artwork_id() -> int:
    artworks = load_json(ARTWORKS_FILE)
    max_id = max((a.get("id", 0) for a in artworks if isinstance(a, dict)), default=0)
    return max_id + 1

def save_artwork(artwork: Dict) -> None:
    artworks = load_json(ARTWORKS_FILE)
    artworks.append(artwork)
    save_json(ARTWORKS_FILE, artworks)

def save_all_artworks(artworks: List[Dict]) -> None:
    save_json(ARTWORKS_FILE, artworks)

def get_artwork_by_id(artwork_id: int) -> Optional[Dict]:
    artworks = load_json(ARTWORKS_FILE)
    for artwork in artworks:
        if artwork.get("id") == artwork_id:
            return artwork
    return None

def update_artwork(artwork_id: int, updated_data: Dict) -> bool:
    artworks = load_json(ARTWORKS_FILE)
    for i, artwork in enumerate(artworks):
        if artwork.get("id") == artwork_id:
            preserved_fields = {
                "id": artwork["id"],
                "artist": artwork["artist"],
                "upload_date": artwork.get("upload_date", datetime.date.today().isoformat())
            }
            artworks[i] = {**preserved_fields, **updated_data}
            save_json(ARTWORKS_FILE, artworks)
            return True
    return False

def remove_artwork(artwork_id: int) -> bool:
    artworks = load_json(ARTWORKS_FILE)
    initial_count = len(artworks)
    artworks = [a for a in artworks if a.get("id") != artwork_id]
    if len(artworks) < initial_count:
        save_json(ARTWORKS_FILE, artworks)
        return True
    return False

def get_artist_artworks(username: str) -> List[Dict]:
    artworks = load_json(ARTWORKS_FILE)
    return [a for a in artworks if a.get("artist") == username]

# --- Blog Management ---
def get_user_blogs(username: str) -> List[Dict]:
    blogs = load_json(BLOGS_FILE)
    return [b for b in blogs if b.get("author") == username]

def save_blog_entry(blog: Dict):
    blogs = load_json(BLOGS_FILE)
    blog['id'] = max((b.get("id", 0) for b in blogs if "id" in b), default=0) + 1
    blog['date'] = datetime.datetime.now().strftime("%Y-%m-%d")
    blogs.append(blog)
    save_json(BLOGS_FILE, blogs)

def get_all_blogs() -> List[Dict]:
    return load_json(BLOGS_FILE)

# --- Portfolio Management ---
def load_portfolios() -> List[Dict]:
    path = get_file_path(PORTFOLIOS_FILE)
    if os.path.exists(path):
        try:
            with open(path, "r", encoding="utf-8") as f:
                return json.load(f)
        except json.JSONDecodeError:
            return []
    return []

def save_portfolios(portfolios: List[Dict]):
    path = get_file_path(PORTFOLIOS_FILE)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(portfolios, f, indent=4, ensure_ascii=False)

def get_portfolio(username: str) -> Optional[Dict]:
    portfolios = load_portfolios()
    for p in portfolios:
        if p.get("username") == username:
            return p
    return None

def save_portfolio_entry(entry: Dict):
    portfolios = load_portfolios()
    for i, p in enumerate(portfolios):
        if p.get("username") == entry["username"]:
            portfolios[i] = entry
            save_portfolios(portfolios)
            return
    portfolios.append(entry)
    save_portfolios(portfolios)

# --- Cart Management ---
def add_to_cart(username: str, item: Dict) -> None:
    username = username.strip()
    cart = load_json(CART_FILE)
    cart.append({"username": username, "item": item, "added_date": datetime.date.today().isoformat()})
    save_json(CART_FILE, cart)

def get_cart(username: str) -> List[Dict]:
    username = username.strip()
    return [c for c in load_json(CART_FILE) if c.get("username") == username]

def clear_cart(username: str) -> None:
    username = username.strip()
    cart = load_json(CART_FILE)
    cart = [c for c in cart if c.get("username") != username]
    save_json(CART_FILE, cart)

def remove_from_cart(username: str, item_id: int) -> bool:
    username = username.strip()
    cart = load_json(CART_FILE)
    initial_count = len(cart)
    cart = [c for c in cart if not (c.get("username") == username and c.get("item", {}).get("id") == item_id)]
    if len(cart) < initial_count:
        save_json(CART_FILE, cart)
        return True
    return False

# --- Order Management ---
def place_order(username: str, items: List[Dict]) -> Dict:
    if not items:
        return {}

    orders = load_json(ORDERS_FILE)
    order_id = max((o.get("order_id", 0) for o in orders), default=0) + 1

    order_entry = {
        "order_id": order_id,
        "username": username.strip(),
        "items": items,
        "order_date": datetime.datetime.now().isoformat(),
        "status": "pending"
    }

    orders.append(order_entry)
    save_json(ORDERS_FILE, orders)
    return order_entry

def get_orders(username: str) -> List[Dict]:
    username = username.strip()
    return [o for o in load_json(ORDERS_FILE) if o.get("username") == username]

def get_order_by_id(order_id: int) -> Optional[Dict]:
    orders = load_json(ORDERS_FILE)
    for order in orders:
        if order.get("order_id") == order_id:
            return order
    return None

# --- File Management ---
def save_uploaded_file(file, subdirectory: str = "") -> Optional[str]:
    """Save uploaded file to uploads/ subdirectory and return relative path."""
    if not file:
        return None

    base_upload_dir = os.path.join(BASE_DIR, UPLOADS_DIR)
    if not os.path.exists(base_upload_dir):
        os.makedirs(base_upload_dir)

    if subdirectory:
        subdir_path = os.path.join(base_upload_dir, subdirectory)
        if not os.path.exists(subdir_path):
            os.makedirs(subdir_path)
    else:
        subdir_path = base_upload_dir

    timestamp = datetime.datetime.now().strftime("%Y%m%d%H%M%S")
    filename = f"{timestamp}_{file.name}"
    filepath = os.path.join(subdir_path, filename)

    try:
        with open(filepath, "wb") as f:
            f.write(file.getbuffer())
        # Return relative path from BASE_DIR for storing in JSON and later use
        rel_path = os.path.relpath(filepath, BASE_DIR)
        return rel_path.replace("\\", "/")  # normalize for forward slashes on Windows
    except IOError as e:
        logger.error(f"Error saving file: {e}")
        return None

def delete_file(filepath: str) -> bool:
    """Delete file by relative or absolute path."""
    # Normalize path relative to BASE_DIR
    if not filepath:
        return False
    abs_path = filepath if os.path.isabs(filepath) else os.path.join(BASE_DIR, filepath)
    if os.path.exists(abs_path):
        try:
            os.remove(abs_path)
            return True
        except OSError as e:
            logger.error(f"Error deleting file: {e}")
    return False
