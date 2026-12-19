import streamlit as st
import json
import os
import html

st.set_page_config(
    page_title="Swiggy Campus Connect",
    page_icon="🍔",
    layout="wide"
)

# --------------------------------
# DATA STORAGE (unchanged)
# --------------------------------

STUDENT_FILE = "students.json"
GROUP_FILE = "groups.json"


def load_data(filename):
    if os.path.exists(filename):
        with open(filename, "r") as file:
            return json.load(file)
    return {}


def save_data(filename, data):
    with open(filename, "w") as file:
        json.dump(data, file, indent=4)


# --------------------------------
# RESTAURANTS AND MENU
# --------------------------------

# Your original menu: kept exactly as it was (backend uses this).
restaurants = {
    "Andhra Spice": {
        "Chicken Biryani": 180,
        "Veg Biryani": 120,
        "Paneer Fry": 140
    },
    "Food Street": {
        "Fried Rice": 100,
        "Noodles": 90,
        "Veg Manchuria": 110
    },
    "Pizza Corner": {
        "Veg Pizza": 150,
        "Cheese Pizza": 180,
        "Garlic Bread": 100
    }
}

# NEW: extra display details. All of this is SAMPLE DATA for the demo.
RESTAURANT_INFO = {
    "Andhra Spice": {"emoji": "🍛", "cuisine": "Andhra",
                     "tagline": "Spicy biryanis and curries",
                     "rating": "4.3", "time": "25-30 min"},
    "Food Street": {"emoji": "🍜", "cuisine": "Chinese",
                    "tagline": "Quick Indo-Chinese favourites",
                    "rating": "4.1", "time": "20-25 min"},
    "Pizza Corner": {"emoji": "🍕", "cuisine": "Italian",
                     "tagline": "Cheesy pizzas and sides",
                     "rating": "4.4", "time": "30-35 min"},
}

NON_VEG_ITEMS = {"Chicken Biryani"}   # every other item is vegetarian

ITEM_EMOJI = {
    "Chicken Biryani": "🍗", "Veg Biryani": "🍚", "Paneer Fry": "🧀",
    "Fried Rice": "🍳", "Noodles": "🍜", "Veg Manchuria": "🥡",
    "Veg Pizza": "🍕", "Cheese Pizza": "🧀", "Garlic Bread": "🥖",
}

SLOTS = ["12:30 PM", "1:00 PM", "1:30 PM", "7:00 PM"]

# Max price used when recommending a dish for each budget option
BUDGET_LIMIT = {
    "Below ₹100": 100,
    "₹100–₹200": 200,
    "₹200–₹300": 300,
    "Above ₹300": 10000,
}

# Sample value for the demo only: no real delivery partner is involved.
SAMPLE_DELIVERY_FEE = 30

# --------------------------------
# PAGE NAMES
# --------------------------------

PAGE_HOME = "🏠 Home"
PAGE_REGISTER = "📝 Registration"
PAGE_ORDER = "🍱 Group Order"
PAGE_TWIN = "❤️ Taste Twin"
PAGES = [PAGE_HOME, PAGE_REGISTER, PAGE_ORDER, PAGE_TWIN]

if "page" not in st.session_state:
    st.session_state["page"] = PAGE_HOME

# --------------------------------
# STYLING (CSS)
# --------------------------------
# All the look-and-feel lives here. Class names start with "cc-"
# (campus connect) so they never clash with Streamlit's own styles.

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Poppins:wght@400;500;600;700;800&display=swap');

.stApp, .stApp p, .stApp label, .stApp h1, .stApp h2, .stApp h3,
.stApp h4, .stApp button, .stApp input,
[class^="cc-"], [class*=" cc-"] {
    font-family: 'Poppins', sans-serif;
}

.block-container { padding-top: 1.5rem; max-width: 1200px; }
#MainMenu, footer { visibility: hidden; }
[data-testid="stSidebar"] { background: #FFF7EE; }

/* ---------- Hero banner ---------- */
.cc-hero {
    background: linear-gradient(135deg, #FC8019 0%, #FF5E62 100%);
    color: #fff; padding: 2.2rem 2rem; border-radius: 24px;
    margin-bottom: 1.2rem; box-shadow: 0 10px 30px rgba(252,128,25,.3);
}
.cc-hero-title { font-size: 2.2rem; font-weight: 800; line-height: 1.2; margin-bottom: .4rem; }
.cc-hero-sub { opacity: .95; font-size: 1.05rem; margin: 0; }

/* ---------- Cards ---------- */
.cc-card {
    background: #fff; border: 1px solid #F0F0F5; border-radius: 18px;
    padding: 1.1rem 1.2rem; box-shadow: 0 2px 12px rgba(40,44,63,.06);
    color: #282C3F; margin-bottom: .8rem;
}
.cc-card-title { font-weight: 700; font-size: 1.05rem; margin-bottom: .25rem; }
.cc-muted { color: #7E808C; font-size: .88rem; }
.cc-emoji { font-size: 2.1rem; }
.cc-selected { border: 2px solid #FC8019; background: #FFF9F3; }

.cc-grid {
    display: grid; gap: 1rem; margin-bottom: 1rem;
    grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
}
.cc-stat { text-align: center; }
.cc-stat-num { font-size: 2rem; font-weight: 800; color: #FC8019; }

/* ---------- Chips and avatars ---------- */
.cc-chip {
    display: inline-block; background: #FFF1E3; color: #C75F00;
    border-radius: 999px; padding: .2rem .75rem; font-size: .8rem;
    font-weight: 500; margin: .15rem .3rem .15rem 0;
}
.cc-chip-grey { background: #F1F1F4; color: #4A4D5C; }
.cc-chip-green { background: #E6F7EC; color: #1B7A3E; }
.cc-avatar {
    display: inline-grid; place-items: center; width: 40px; height: 40px;
    border-radius: 50%; color: #fff; font-weight: 700; font-size: .9rem;
    background: linear-gradient(135deg, #FC8019, #FF5E62);
}
.cc-avatar-lg { width: 72px; height: 72px; font-size: 1.6rem; flex-shrink: 0; }

/* ---------- Veg / non-veg marks ---------- */
.cc-veg {
    display: inline-block; width: 14px; height: 14px; border: 2px solid #0F8A3C;
    border-radius: 3px; position: relative; vertical-align: middle; margin-right: 6px;
}
.cc-veg::after { content: ""; position: absolute; inset: 2px; border-radius: 50%; background: #0F8A3C; }
.cc-nonveg { border-color: #C0392B; }
.cc-nonveg::after { background: #C0392B; }

/* ---------- Steps ---------- */
.cc-steps { display: flex; gap: .6rem; flex-wrap: wrap; margin-bottom: 1rem; }
.cc-step {
    flex: 1 1 140px; background: #fff; border: 1px solid #F0F0F5; border-radius: 14px;
    padding: .6rem .8rem; font-size: .85rem; font-weight: 600; color: #282C3F;
}
.cc-step span { color: #FC8019; margin-right: .3rem; }

/* ---------- Order rows ---------- */
.cc-row {
    display: flex; justify-content: space-between; gap: .6rem; flex-wrap: wrap;
    padding: .5rem 0; border-bottom: 1px dashed #E9E9EB; font-size: .92rem; color: #282C3F;
}

/* ---------- Taste Twin ---------- */
.cc-match { display: flex; gap: 1.5rem; align-items: center; flex-wrap: wrap; }
.cc-ring {
    width: 120px; height: 120px; border-radius: 50%; display: grid; place-items: center;
    background: conic-gradient(#FC8019 calc(var(--p) * 1%), #EEE 0); flex-shrink: 0;
}
.cc-ring span {
    width: 92px; height: 92px; border-radius: 50%; background: #fff; display: grid;
    place-items: center; font-weight: 800; font-size: 1.5rem; color: #282C3F;
}
.cc-bar-row {
    display: grid; grid-template-columns: 80px 1fr 52px; gap: .6rem;
    align-items: center; font-size: .85rem; margin: .35rem 0; color: #282C3F;
}
.cc-bar { background: #F1F1F4; border-radius: 99px; height: 8px; overflow: hidden; }
.cc-bar > div { height: 100%; background: linear-gradient(90deg, #FC8019, #FF5E62); }
.cc-reco { background: #FFF5EB; border: 1px dashed #FC8019; }

/* ---------- Buttons ---------- */
.stButton > button, .stFormSubmitButton > button {
    border-radius: 12px; font-weight: 600; padding: .5rem 1rem;
}
.stButton > button[kind="primary"], .stFormSubmitButton > button[kind="primary"],
button[data-testid="stBaseButton-primary"], button[data-testid="stBaseButton-primaryFormSubmit"] {
    background: #FC8019; color: #fff; border: none;
}

/* ---------- Mobile ---------- */
@media (max-width: 640px) {
    .cc-hero { padding: 1.4rem 1.1rem; }
    .cc-hero-title { font-size: 1.6rem; }
    .cc-match { flex-direction: column; text-align: center; }
    .cc-bar-row { grid-template-columns: 70px 1fr 48px; }
}
</style>
"""

st.markdown(CSS, unsafe_allow_html=True)


# --------------------------------
# SMALL HELPER FUNCTIONS (all new)
# --------------------------------

def flat(text):
    # Streamlit can mistake indented HTML for a code block.
    # This removes the indentation so our cards always render properly.
    return " ".join(line.strip() for line in text.splitlines())


def show(text):
    st.markdown(flat(text), unsafe_allow_html=True)


def esc(text):
    # Makes user-typed text safe to place inside HTML.
    return html.escape(str(text))


def initials(name):
    parts = name.split()
    if not parts:
        return "?"
    if len(parts) == 1:
        return parts[0][0].upper()
    return (parts[0][0] + parts[-1][0]).upper()


def chips(items, extra=""):
    return "".join(
        f'<span class="cc-chip {extra}">{esc(i)}</span>' for i in items
    )


def go_to(page):
    # Used as a button callback to jump to another page.
    st.session_state["page"] = page


def pick_item(restaurant, item):
    st.session_state["picked"] = (restaurant, item)


def hero(title, subtitle):
    show(f"""
        <div class="cc-hero">
        <div class="cc-hero-title">{title}</div>
        <p class="cc-hero-sub">{subtitle}</p>
        </div>
    """)


def veg_mark(item):
    cls = "cc-veg cc-nonveg" if item in NON_VEG_ITEMS else "cc-veg"
    return f'<span class="{cls}"></span>'


def profile_card(s):
    return f"""
        <div class="cc-card">
        <div style="display:flex;gap:1rem;align-items:center;">
        <div class="cc-avatar cc-avatar-lg">{esc(initials(s['name']))}</div>
        <div>
        <div class="cc-card-title">{esc(s['name'])}</div>
        <div class="cc-muted">{esc(s['roll_number'])} · {esc(s['college'])}</div>
        </div></div>
        <div style="margin-top:.7rem">
        {chips(s['cuisine'])}
        {chips([s['food'], '🌶️ ' + s['spice'], '💰 ' + s['budget']], 'cc-chip-grey')}
        </div></div>
    """


def calculate_match(current, other):
    # Same weights as before: 40 / 30 / 20 / 10.
    # Only change: cuisine now gives PARTIAL points for shared cuisines.
    mine = set(current["cuisine"])
    theirs = set(other["cuisine"])
    union = mine | theirs

    cuisine_points = round(40 * len(mine & theirs) / len(union)) if union else 0
    food_points = 30 if current["food"] == other["food"] else 0
    spice_points = 20 if current["spice"] == other["spice"] else 0
    budget_points = 10 if current["budget"] == other["budget"] else 0

    return {
        "score": cuisine_points + food_points + spice_points + budget_points,
        "shared": sorted(mine & theirs),
        "breakdown": [
            ("Cuisine", cuisine_points, 40),
            ("Food type", food_points, 30),
            ("Spice", spice_points, 20),
            ("Budget", budget_points, 10),
        ],
    }


def recommend_dish(twin):
    # Picks a dish from the menu that suits the twin's food type,
    # budget and favourite cuisines.
    limit = BUDGET_LIMIT.get(twin["budget"], 10000)
    best = None

    for rest_name, menu in restaurants.items():
        for item, price in menu.items():
            if twin["food"] == "Vegetarian" and item in NON_VEG_ITEMS:
                continue
            if price > limit:
                continue

            points = 0
            if RESTAURANT_INFO[rest_name]["cuisine"] in twin["cuisine"]:
                points += 2
            if twin["food"] == "Non-Vegetarian" and item in NON_VEG_ITEMS:
                points += 1

            if best is None or points > best[0]:
                best = (points, rest_name, item, price)

    return best


def match_label(score):
    if score >= 80:
        return "🔥 Food Soulmate"
    if score >= 60:
        return "😋 Great Match"
    if score >= 40:
        return "🙂 Good Match"
    return "🌱 Try Something New Together"


# --------------------------------
# SIDEBAR
# --------------------------------

with st.sidebar:
    show("""
        <div style="font-size:1.4rem;font-weight:800;color:#FC8019;">🍔 Campus Connect</div>
        <div class="cc-muted" style="margin-bottom:1rem;">Order together. Eat better.</div>
    """)

    st.radio(
        "Navigation",
        PAGES,
        key="page",
        label_visibility="collapsed"
    )

    st.divider()
    st.caption(
        "Student prototype built for a college project. "
        "Not affiliated with or integrated with Swiggy."
    )

page = st.session_state["page"]

# Reload saved information
students = load_data(STUDENT_FILE)
groups = load_data(GROUP_FILE)


# --------------------------------
# HOME
# --------------------------------

if page == PAGE_HOME:

    hero(
        "Swiggy Campus Connect 🍔",
        "Discover food. Order together. Enjoy more!"
    )

    total_orders = sum(len(g["orders"]) for g in groups.values())

    show(f"""
        <div class="cc-grid">
        <div class="cc-card cc-stat"><div class="cc-stat-num">{len(students)}</div>
        <div class="cc-muted">Registered Students</div></div>
        <div class="cc-card cc-stat"><div class="cc-stat-num">{len(groups)}</div>
        <div class="cc-muted">Active Delivery Groups</div></div>
        <div class="cc-card cc-stat"><div class="cc-stat-num">{total_orders}</div>
        <div class="cc-muted">Orders Placed</div></div>
        </div>
    """)

    st.subheader("✨ What you can do")

    c1, c2, c3 = st.columns(3)

    with c1:
        show("""
            <div class="cc-card"><div class="cc-emoji">📝</div>
            <div class="cc-card-title">Student Registration</div>
            <div class="cc-muted">Create your food profile: cuisines, spice level and budget.</div></div>
        """)
        st.button("Register now →", key="home_reg", on_click=go_to,
                  args=(PAGE_REGISTER,), use_container_width=True)

    with c2:
        show("""
            <div class="cc-card"><div class="cc-emoji">🍱</div>
            <div class="cc-card-title">Campus Group Order</div>
            <div class="cc-muted">Students from your college are grouped automatically by delivery slot.</div></div>
        """)
        st.button("Start a group order →", key="home_order", on_click=go_to,
                  args=(PAGE_ORDER,), use_container_width=True)

    with c3:
        show("""
            <div class="cc-card"><div class="cc-emoji">❤️</div>
            <div class="cc-card-title">Taste Twin</div>
            <div class="cc-muted">Meet the student whose food taste matches yours the most.</div></div>
        """)
        st.button("Find my twin →", key="home_twin", on_click=go_to,
                  args=(PAGE_TWIN,), use_container_width=True)

    st.subheader("🛵 How it works")

    show("""
        <div class="cc-grid">
        <div class="cc-card"><div class="cc-card-title">1. Register</div>
        <div class="cc-muted">Tell us what you love to eat.</div></div>
        <div class="cc-card"><div class="cc-card-title">2. Pick a slot</div>
        <div class="cc-muted">Join the group for your college and delivery time.</div></div>
        <div class="cc-card"><div class="cc-card-title">3. Order your way</div>
        <div class="cc-muted">Everyone chooses their own dish, and the group dashboard totals it up.</div></div>
        </div>
    """)

    st.subheader("🍽️ Restaurants on campus (sample data)")

    cards = ""
    for rest_name, info in RESTAURANT_INFO.items():
        cards += f"""
            <div class="cc-card"><div class="cc-emoji">{info['emoji']}</div>
            <div class="cc-card-title">{rest_name}</div>
            <div class="cc-muted">{info['tagline']}</div>
            <div style="margin-top:.5rem">
            <span class="cc-chip cc-chip-green">⭐ {info['rating']}</span>
            <span class="cc-chip cc-chip-grey">🕒 {info['time']}</span></div></div>
        """
    show(f'<div class="cc-grid">{cards}</div>')
    st.caption("Ratings and delivery times are sample values for demonstration.")


# --------------------------------
# STUDENT REGISTRATION
# --------------------------------

elif page == PAGE_REGISTER:

    hero("👩‍🎓 Student Registration",
         "Tell us your taste. It takes less than a minute.")

    left, right = st.columns([2, 1])

    with left:

        with st.form("registration_form"):

            col_a, col_b = st.columns(2)

            with col_a:
                name = st.text_input("Enter your name")

            with col_b:
                roll_number = st.text_input(
                    "Enter your college roll number"
                )

            college = st.text_input(
                "College Name",
                value="Shri Vishnu Engineering College for Women"
            )

            food = st.radio(
                "Food Preference",
                ["Vegetarian", "Non-Vegetarian", "Both"],
                horizontal=True
            )

            cuisine = st.multiselect(
                "Favourite Cuisines",
                [
                    "Andhra",
                    "South Indian",
                    "North Indian",
                    "Chinese",
                    "Italian",
                    "Continental"
                ]
            )

            col_c, col_d = st.columns(2)

            with col_c:
                spice = st.select_slider(
                    "Spice Preference",
                    options=["Mild", "Medium", "Spicy", "Very Spicy"],
                    value="Medium"
                )

            with col_d:
                budget = st.selectbox(
                    "Budget Per Meal",
                    [
                        "Below ₹100",
                        "₹100–₹200",
                        "₹200–₹300",
                        "Above ₹300"
                    ]
                )

            register = st.form_submit_button(
                "Register Student",
                type="primary",
                use_container_width=True
            )

    with right:
        show("""
            <div class="cc-card">
            <div class="cc-card-title">💡 Good to know</div>
            <div class="cc-muted">
            • Your roll number is your unique ID.<br><br>
            • Registering again with the same roll number <b>updates</b> your profile.<br><br>
            • Your cuisines and spice level decide your Taste Twin match.
            </div></div>
        """)

    # Same save/update logic as before
    if register:

        if not name.strip() or not roll_number.strip():

            st.error("Please enter your name and roll number.")

        elif not cuisine:

            st.error("Please select your favourite cuisine.")

        else:

            roll = roll_number.strip()

            # Save new student or update existing student
            is_existing = roll in students

            students[roll] = {
                "name": name.strip(),
                "roll_number": roll,
                "college": college.strip(),
                "food": food,
                "cuisine": cuisine,
                "spice": spice,
                "budget": budget
            }

            save_data(STUDENT_FILE, students)

            if is_existing:
                st.success(
                    f"Welcome back {name}! "
                    "Your profile has been updated successfully."
                )
            else:
                st.success(
                    f"Welcome {name}! "
                    "Registration successful."
                )
                st.balloons()

            show(profile_card(students[roll]))


# --------------------------------
# CAMPUS GROUP ORDER
# --------------------------------

elif page == PAGE_ORDER:

    hero("🍱 Campus Group Order",
         "Join your campus group, pick your own dish, and see the whole group's order in one place.")

    # Show any message saved before a rerun
    flash = st.session_state.pop("flash", None)
    if flash:
        st.toast(flash, icon="✅")

    if not students:

        st.warning(
            "No students registered yet. "
            "Please register first."
        )

        st.button("Go to Registration →", on_click=go_to,
                  args=(PAGE_REGISTER,))

    else:

        show("""
            <div class="cc-steps">
            <div class="cc-step"><span>1</span>Select student</div>
            <div class="cc-step"><span>2</span>Join slot group</div>
            <div class="cc-step"><span>3</span>Order your dish</div>
            <div class="cc-step"><span>4</span>Group dashboard</div>
            </div>
        """)

        # ----------------------------
        # STEP 1: SELECT STUDENT
        # ----------------------------

        st.subheader("1️⃣ Select Student")

        student_id = st.selectbox(
            "Login as a registered student",
            list(students.keys()),
            format_func=lambda x:
                students[x]["name"] + " (" + x + ")"
        )

        student = students[student_id]

        show(profile_card(student))

        st.divider()

        # ----------------------------
        # STEP 2: DELIVERY SLOT
        # ----------------------------

        st.subheader("2️⃣ Select Delivery Slot")

        slot = st.radio(
            "When would you like your food?",
            SLOTS,
            horizontal=True
        )

        if st.button("Find My Campus Group", type="primary"):

            group_id = student["college"] + "_" + slot

            if group_id not in groups:

                groups[group_id] = {
                    "college": student["college"],
                    "slot": slot,
                    "members": [],
                    "orders": []
                }

            if student_id not in groups[group_id]["members"]:

                groups[group_id]["members"].append(student_id)

            save_data(GROUP_FILE, groups)

            st.session_state["flash"] = (
                f"You have been automatically assigned to the {slot} campus group!"
            )

            st.rerun()

        # Find this student's groups
        groups = load_data(GROUP_FILE)

        student_groups = []

        for group_id, group in groups.items():

            if student_id in group["members"]:

                student_groups.append(group_id)

        st.divider()

        # ----------------------------
        # STEP 3: INDIVIDUAL ORDER
        # ----------------------------

        st.subheader("3️⃣ Place Your Individual Order")

        if student_groups:

            chosen_group = st.selectbox(
                "Your delivery group",
                student_groups,
                format_func=lambda x:
                    groups[x]["slot"] + " - Campus Group"
            )

            # Show the student's current order in this group (if any)
            for existing in groups[chosen_group]["orders"]:
                if existing["student_id"] == student_id:
                    show(f"""
                        <div class="cc-card cc-selected">
                        <div class="cc-muted">Your current order in this group</div>
                        <div class="cc-card-title">{esc(existing['food'])} · {esc(existing['restaurant'])} · ₹{existing['price']}</div>
                        <div class="cc-muted">Placing a new order will replace it.</div></div>
                    """)

            restaurant = st.radio(
                "Choose Restaurant",
                list(restaurants.keys()),
                horizontal=True,
                format_func=lambda r:
                    RESTAURANT_INFO[r]["emoji"] + " " + r
            )

            info = RESTAURANT_INFO[restaurant]
            menu = restaurants[restaurant]

            show(f"""
                <div class="cc-card"><div style="display:flex;gap:1rem;align-items:center;">
                <div class="cc-emoji">{info['emoji']}</div>
                <div><div class="cc-card-title">{restaurant}</div>
                <div class="cc-muted">{info['tagline']}</div>
                <span class="cc-chip cc-chip-green">⭐ {info['rating']}</span>
                <span class="cc-chip cc-chip-grey">🕒 {info['time']}</span></div></div></div>
            """)

            st.caption("Restaurant details are sample data for the demo.")

            picked = st.session_state.get("picked")

            menu_cols = st.columns(len(menu))

            for col, (item, item_price) in zip(menu_cols, menu.items()):

                with col:

                    is_picked = picked == (restaurant, item)
                    extra = " cc-selected" if is_picked else ""

                    show(f"""
                        <div class="cc-card{extra}">
                        <div class="cc-emoji">{ITEM_EMOJI.get(item, '🍽️')}</div>
                        <div class="cc-card-title">{veg_mark(item)}{item}</div>
                        <div class="cc-muted">₹{item_price}</div>
                        {'<span class="cc-chip cc-chip-green">✅ Selected</span>' if is_picked else ''}
                        </div>
                    """)

                    st.button(
                        "Select",
                        key=f"pick_{restaurant}_{item}",
                        on_click=pick_item,
                        args=(restaurant, item),
                        use_container_width=True
                    )

            # Order summary + place order (same logic as before)
            picked = st.session_state.get("picked")

            if picked and picked[0] == restaurant and picked[1] in menu:

                food_item = picked[1]
                price = menu[food_item]

                show(f"""
                    <div class="cc-card cc-reco">
                    <div class="cc-muted">Your order summary</div>
                    <div class="cc-card-title">{ITEM_EMOJI.get(food_item, '🍽️')} {food_item} · {restaurant}</div>
                    <div class="cc-card-title" style="color:#FC8019;">Food Price: ₹{price}</div></div>
                """)

                if st.button("Place My Order", type="primary"):

                    group = groups[chosen_group]

                    # One order per student per group.
                    # A new order replaces their previous choice.

                    group["orders"] = [
                        order for order in group["orders"]
                        if order["student_id"] != student_id
                    ]

                    group["orders"].append({
                        "student_id": student_id,
                        "student": student["name"],
                        "restaurant": restaurant,
                        "food": food_item,
                        "price": price
                    })

                    save_data(GROUP_FILE, groups)

                    st.session_state.pop("picked", None)
                    st.session_state["flash"] = "Your individual order has been placed!"

                    st.rerun()

            else:

                st.info("👆 Tap **Select** on a dish to build your order.")

        else:

            st.info(
                "Select your delivery slot and find your group first."
            )

        st.divider()

        # ----------------------------
        # STEP 4: GROUP DASHBOARD
        # ----------------------------

        st.subheader("4️⃣ Campus Group Dashboard")

        groups = load_data(GROUP_FILE)

        found_any = False

        for group_id, group in groups.items():

            if student["college"] == group["college"]:

                found_any = True

                member_count = len(group["members"])
                you_in = student_id in group["members"]

                title = f"🍱 {group['slot']} - Campus Group"
                if you_in:
                    title += "  ·  You're in"

                with st.expander(title, expanded=you_in):

                    # Member avatars
                    avatars = ""
                    for member_id in group["members"]:
                        member = students.get(member_id)
                        if member:
                            avatars += f"""
                                <div style="display:inline-flex;align-items:center;gap:.4rem;margin:.2rem .8rem .2rem 0;">
                                <div class="cc-avatar">{esc(initials(member['name']))}</div>
                                <span>{esc(member['name'])}</span></div>
                            """

                    show(f"""
                        <div class="cc-muted">Delivery slot: <b>{group['slot']}</b> · Students joined: <b>{member_count}</b></div>
                        <div style="margin:.6rem 0;">{avatars}</div>
                    """)

                    st.markdown("**Individual Orders**")

                    if group["orders"]:

                        rows = ""
                        for order in group["orders"]:
                            rows += f"""
                                <div class="cc-row">
                                <span>👤 {esc(order['student'])}</span>
                                <span>{esc(order['food'])} · {esc(order['restaurant'])}</span>
                                <b>₹{order['price']}</b></div>
                            """
                        show(rows)

                    else:

                        st.info("No orders placed yet.")

                    total = sum(
                        order["price"]
                        for order in group["orders"]
                    )

                    # Sample delivery-fee split (demo value only)
                    fee_each = SAMPLE_DELIVERY_FEE / member_count if member_count else 0

                    m1, m2, m3 = st.columns(3)

                    m1.metric("Total Food Orders", len(group["orders"]))
                    m2.metric("Total Food Value", f"₹{total}")
                    m3.metric("Sample Delivery Share", f"₹{fee_each:.0f} each")

                    st.caption(
                        f"Delivery share uses a sample ₹{SAMPLE_DELIVERY_FEE} fee "
                        "split between members. Demo value only. No real delivery integration."
                    )

        if not found_any:
            st.info("No groups for your college yet. Join a slot above!")


# --------------------------------
# TASTE TWIN
# --------------------------------

elif page == PAGE_TWIN:

    hero("❤️ Swiggy Taste Twin",
         "Find the student who matches your food taste the most!")

    if len(students) < 2:

        st.warning(
            "At least two students must register "
            "to find your Taste Twin."
        )

        st.button("Go to Registration →", on_click=go_to,
                  args=(PAGE_REGISTER,))

    else:

        st.subheader("👤 Select Your Profile")

        student_id = st.selectbox(
            "Who are you?",
            list(students.keys()),
            format_func=lambda x:
                students[x]["name"] + " (" + x + ")"
        )

        current = students[student_id]

        st.success(f"Welcome, {current['name']}!")

        matches = []

        for other_id, other in students.items():

            if other_id == student_id:
                continue

            result = calculate_match(current, other)

            matches.append({
                "student": other,
                "score": result["score"],
                "shared": result["shared"],
                "breakdown": result["breakdown"],
            })

        # Strongest match first
        matches.sort(key=lambda m: m["score"], reverse=True)

        best = matches[0]
        twin = best["student"]
        score = best["score"]

        st.subheader("❤️ Your Perfect Taste Twin!")

        bars = ""
        for label, pts, mx in best["breakdown"]:
            bars += f"""
                <div class="cc-bar-row"><span>{label}</span>
                <div class="cc-bar"><div style="width:{pts / mx * 100:.0f}%"></div></div>
                <b>{pts}/{mx}</b></div>
            """

        shared_html = (
            chips(best["shared"], "cc-chip-green")
            if best["shared"]
            else '<span class="cc-muted">No shared cuisines yet. A chance to explore!</span>'
        )

        show(f"""
            <div class="cc-card"><div class="cc-match">
            <div class="cc-ring" style="--p:{score}"><span>{score}%</span></div>
            <div style="flex:1;min-width:220px;">
            <div class="cc-muted">{match_label(score)}</div>
            <div class="cc-card-title" style="font-size:1.5rem;">🥰 {esc(twin['name'])}</div>
            <div>{chips(twin['cuisine'])}</div>
            <div>{chips([twin['food'], '🌶️ ' + twin['spice'], '💰 ' + twin['budget']], 'cc-chip-grey')}</div>
            <div style="margin-top:.6rem;" class="cc-muted">Cuisines you both love:</div>
            <div>{shared_html}</div>
            </div></div>
            <div style="margin-top:1rem;">{bars}</div></div>
        """)

        # Personalised recommendation
        reco = recommend_dish(twin)

        if reco:

            _, reco_rest, reco_item, reco_price = reco

            show(f"""
                <div class="cc-card cc-reco">
                <div class="cc-muted">💡 Recommended for you two</div>
                <div class="cc-card-title" style="font-size:1.2rem;">
                {ITEM_EMOJI.get(reco_item, '🍽️')} {veg_mark(reco_item)}{reco_item} from {reco_rest} · ₹{reco_price}</div>
                <div class="cc-muted">{esc(twin['name'])} is a {esc(twin['food']).lower()} eater who likes
                {esc(twin['spice']).lower()} food, and this dish fits their taste and budget. Why not try it together?</div></div>
            """)

        st.button("🍱 Order together in Group Order", type="primary",
                  on_click=go_to, args=(PAGE_ORDER,))

        # Runner-up matches
        others = matches[1:3]

        if others:

            st.subheader("✨ Other good matches")

            cols = st.columns(len(others))

            for col, m in zip(cols, others):

                with col:

                    show(f"""
                        <div class="cc-card">
                        <div style="display:flex;gap:.8rem;align-items:center;">
                        <div class="cc-avatar">{esc(initials(m['student']['name']))}</div>
                        <div><div class="cc-card-title">{esc(m['student']['name'])}</div>
                        <div class="cc-muted">{m['score']}% match</div></div></div>
                        <div class="cc-bar" style="margin-top:.6rem;"><div style="width:{m['score']}%"></div></div>
                        <div style="margin-top:.5rem;">{chips(m['student']['cuisine'])}</div></div>
                    """)