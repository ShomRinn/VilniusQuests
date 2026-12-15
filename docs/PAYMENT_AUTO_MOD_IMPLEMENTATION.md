# VilniusQuests Bot - Payment Integration & Auto-Mod Implementation Plan

**Last Updated:** 2025-10-18

This document outlines the implementation strategy for monetizing the VilniusQuests bot through Telegram Stars payments and enabling player-initiated quest sessions without admin approval.

---

## 🎯 Feature Overview

### Payment Integration

Enable quest creators to monetize their quests by charging players/teams for access using Telegram Stars (Telegram's in-app currency).

### Auto-Mod System

Allow players to start quest sessions automatically after payment, without requiring admin intervention. This enables self-service quest access and scalable monetization.

---

## 💰 Telegram Stars Payment System

### What are Telegram Stars?

- **Telegram's native currency** for in-app purchases
- Integrated payment system (no external gateway needed)
- Users buy Stars in Telegram app, spend in bots
- Bot creators receive payments in Stars, withdraw as fiat
- **Commission:** Telegram takes ~30% (similar to app stores)

### Payment Flow

```
1. Player browses quest catalog
   ↓
2. Player selects paid quest → Sees price (e.g., 100 ⭐)
   ↓
3. Player clicks "Buy Access" → Telegram payment UI opens
   ↓
4. Player confirms purchase → Telegram processes payment
   ↓
5. Bot receives payment webhook → Grants quest access
   ↓
6. Session auto-created → Player can start immediately
   ↓
7. Bot notifies player → Sends quest details
```

---

## 📊 Database Schema Changes

### New Tables

#### 1. Quest Pricing
```sql
CREATE TABLE quest_pricing (
    id SERIAL PRIMARY KEY,
    event_id INTEGER NOT NULL REFERENCES events(id) ON DELETE CASCADE,
    price_stars INTEGER NOT NULL,  -- Price in Telegram Stars
    pricing_type VARCHAR(20) NOT NULL,  -- 'one_time', 'subscription', 'per_player'
    is_active BOOLEAN DEFAULT true,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW(),

    -- Subscription fields (if applicable)
    subscription_duration_days INTEGER,  -- NULL for one-time

    UNIQUE(event_id)
);
```

#### 2. User Payments
```sql
CREATE TABLE user_payments (
    id SERIAL PRIMARY KEY,
    user_id BIGINT NOT NULL,  -- Telegram user ID
    event_id INTEGER NOT NULL REFERENCES events(id),
    pricing_id INTEGER REFERENCES quest_pricing(id),

    -- Payment details
    amount_stars INTEGER NOT NULL,
    telegram_payment_charge_id VARCHAR(255) UNIQUE,  -- Telegram's payment ID
    provider_payment_charge_id VARCHAR(255),

    -- Status
    status VARCHAR(20) NOT NULL,  -- 'pending', 'completed', 'refunded', 'failed'
    payment_method VARCHAR(50),  -- 'telegram_stars'

    -- Subscription tracking
    access_granted_at TIMESTAMP,
    access_expires_at TIMESTAMP,  -- NULL for lifetime access

    -- Metadata
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW(),

    INDEX idx_user_event (user_id, event_id),
    INDEX idx_status (status),
    INDEX idx_telegram_charge (telegram_payment_charge_id)
);
```

#### 3. Quest Access Control
```sql
CREATE TABLE quest_access (
    id SERIAL PRIMARY KEY,
    user_id BIGINT NOT NULL,
    event_id INTEGER NOT NULL REFERENCES events(id) ON DELETE CASCADE,

    -- Access type
    access_type VARCHAR(20) NOT NULL,  -- 'free', 'purchased', 'subscription', 'admin_granted'
    payment_id INTEGER REFERENCES user_payments(id),  -- NULL for free/admin

    -- Status
    is_active BOOLEAN DEFAULT true,
    granted_by INTEGER,  -- Admin user ID if admin_granted
    granted_at TIMESTAMP DEFAULT NOW(),
    expires_at TIMESTAMP,  -- NULL for lifetime

    -- Usage tracking
    sessions_created INTEGER DEFAULT 0,
    last_used_at TIMESTAMP,

    created_at TIMESTAMP DEFAULT NOW(),

    UNIQUE(user_id, event_id),
    INDEX idx_user_access (user_id, is_active),
    INDEX idx_event_access (event_id, is_active)
);
```

#### 4. Subscription Plans (Optional - Future)
```sql
CREATE TABLE subscription_plans (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    description TEXT,
    price_stars INTEGER NOT NULL,
    duration_days INTEGER NOT NULL,  -- 30, 90, 365

    -- Benefits
    max_quests_access INTEGER,  -- NULL = unlimited
    priority_support BOOLEAN DEFAULT false,
    can_create_quests BOOLEAN DEFAULT false,

    is_active BOOLEAN DEFAULT true,
    created_at TIMESTAMP DEFAULT NOW()
);
```

---

## 🔧 Implementation Tasks

### Phase 1: Database & Models (Week 1)

#### Task 1.1: Create Database Models
**File:** `bot/database/models.py`

```python
class QuestPricing(Base):
    __tablename__ = "quest_pricing"

    id = Column(Integer, primary_key=True)
    event_id = Column(Integer, ForeignKey("events.id"), nullable=False, unique=True)
    price_stars = Column(Integer, nullable=False)
    pricing_type = Column(String(20), nullable=False)  # one_time, subscription, per_player
    is_active = Column(Boolean, default=True)
    subscription_duration_days = Column(Integer, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    event = relationship("Event", back_populates="pricing")
    payments = relationship("UserPayment", back_populates="pricing")

class UserPayment(Base):
    __tablename__ = "user_payments"

    id = Column(Integer, primary_key=True)
    user_id = Column(BigInteger, nullable=False)
    event_id = Column(Integer, ForeignKey("events.id"), nullable=False)
    pricing_id = Column(Integer, ForeignKey("quest_pricing.id"))
    amount_stars = Column(Integer, nullable=False)
    telegram_payment_charge_id = Column(String(255), unique=True)
    provider_payment_charge_id = Column(String(255))
    status = Column(String(20), nullable=False)  # pending, completed, refunded, failed
    payment_method = Column(String(50))
    access_granted_at = Column(DateTime)
    access_expires_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    event = relationship("Event")
    pricing = relationship("QuestPricing", back_populates="payments")
    quest_access = relationship("QuestAccess", back_populates="payment")

class QuestAccess(Base):
    __tablename__ = "quest_access"

    id = Column(Integer, primary_key=True)
    user_id = Column(BigInteger, nullable=False)
    event_id = Column(Integer, ForeignKey("events.id"), nullable=False)
    access_type = Column(String(20), nullable=False)  # free, purchased, subscription, admin_granted
    payment_id = Column(Integer, ForeignKey("user_payments.id"), nullable=True)
    is_active = Column(Boolean, default=True)
    granted_by = Column(BigInteger, nullable=True)
    granted_at = Column(DateTime, default=datetime.utcnow)
    expires_at = Column(DateTime, nullable=True)
    sessions_created = Column(Integer, default=0)
    last_used_at = Column(DateTime)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    event = relationship("Event")
    payment = relationship("UserPayment", back_populates="quest_access")
```

#### Task 1.2: Database Migration
**File:** `migrations/001_add_payment_tables.sql`

```sql
-- Create tables
-- (Use SQL from "Database Schema Changes" section above)

-- Update Event model to have pricing relationship
ALTER TABLE events ADD COLUMN is_paid BOOLEAN DEFAULT false;
ALTER TABLE events ADD COLUMN auto_start_enabled BOOLEAN DEFAULT false;
```

---

### Phase 2: Payment Handler Implementation (Week 2)

#### Task 2.1: Set Up Telegram Payments
**File:** `bot/handlers/commands/payment_commands.py`

```python
from telegram import LabeledPrice, Update
from telegram.ext import CallbackContext, PreCheckoutQueryHandler, MessageHandler

async def setup_quest_pricing_command(update: Update, context: CallbackContext):
    """Admin command to set pricing for a quest.

    Usage: /set_price <event_id> <price_stars> [subscription_days]
    """
    user_id = update.effective_user.id

    # Check admin access
    if not check_admin_access(user_id):
        await update.message.reply_text("⛔ Admin access required")
        return

    # Parse arguments
    args = context.args
    if len(args) < 2:
        await update.message.reply_text(
            "Usage: /set_price <event_id> <price_stars> [subscription_days]\n"
            "Example: /set_price 123 100 30"
        )
        return

    event_id = int(args[0])
    price_stars = int(args[1])
    subscription_days = int(args[2]) if len(args) > 2 else None

    # Validate event exists
    event = db_manager.get_event(event_id)
    if not event:
        await update.message.reply_text("❌ Event not found")
        return

    # Create or update pricing
    pricing_type = "subscription" if subscription_days else "one_time"
    pricing = db_manager.set_quest_pricing(
        event_id=event_id,
        price_stars=price_stars,
        pricing_type=pricing_type,
        subscription_duration_days=subscription_days
    )

    await update.message.reply_text(
        f"✅ Pricing set for '{event.title}':\n"
        f"💰 Price: {price_stars} ⭐\n"
        f"📅 Type: {pricing_type}"
        + (f"\n⏰ Duration: {subscription_days} days" if subscription_days else "")
    )

async def browse_quests_command(update: Update, context: CallbackContext):
    """Show catalog of available quests with prices."""
    user_id = update.effective_user.id

    # Get all published quests
    quests = db_manager.get_published_quests_with_pricing()

    if not quests:
        await update.message.reply_text("📭 No quests available yet")
        return

    # Build catalog message
    message = "🗺️ **Available Quests**\n\n"

    for quest in quests:
        # Check if user has access
        has_access = db_manager.user_has_quest_access(user_id, quest.id)

        if has_access:
            status = "✅ Owned"
        elif quest.pricing:
            status = f"💰 {quest.pricing.price_stars} ⭐"
        else:
            status = "🆓 Free"

        message += (
            f"{quest.title}\n"
            f"   {quest.description[:100]}...\n"
            f"   {status} | 📊 {quest.stage_count} stages\n\n"
        )

    # Add inline keyboard with buy buttons
    keyboard = []
    for quest in quests:
        has_access = db_manager.user_has_quest_access(user_id, quest.id)
        if not has_access and quest.pricing:
            keyboard.append([
                InlineKeyboardButton(
                    f"Buy: {quest.title} ({quest.pricing.price_stars} ⭐)",
                    callback_data=f"buy_quest:{quest.id}"
                )
            ])
        elif not has_access and not quest.pricing:
            keyboard.append([
                InlineKeyboardButton(
                    f"Start: {quest.title} (Free)",
                    callback_data=f"start_free_quest:{quest.id}"
                )
            ])

    reply_markup = InlineKeyboardMarkup(keyboard)
    await update.message.reply_text(message, reply_markup=reply_markup, parse_mode="Markdown")

async def handle_buy_quest_callback(update: Update, context: CallbackContext):
    """Handle buy quest button click."""
    query = update.callback_query
    await query.answer()

    # Parse event_id from callback data
    event_id = int(query.data.split(":")[1])
    user_id = update.effective_user.id

    # Get quest and pricing
    quest = db_manager.get_event(event_id)
    pricing = db_manager.get_quest_pricing(event_id)

    if not pricing:
        await query.edit_message_text("❌ Quest is not for sale")
        return

    # Create invoice
    title = f"Access to {quest.title}"
    description = quest.description[:255]  # Telegram limit
    payload = f"quest_access:{event_id}:{user_id}"
    currency = "XTR"  # Telegram Stars currency code
    prices = [LabeledPrice(label="Quest Access", amount=pricing.price_stars)]

    # Send invoice
    await context.bot.send_invoice(
        chat_id=update.effective_chat.id,
        title=title,
        description=description,
        payload=payload,
        provider_token="",  # Empty for Telegram Stars
        currency=currency,
        prices=prices,
        start_parameter=f"quest_{event_id}"
    )

async def precheckout_callback(update: Update, context: CallbackContext):
    """Handle pre-checkout query (final validation before payment)."""
    query = update.pre_checkout_query

    # Parse payload
    parts = query.invoice_payload.split(":")
    if len(parts) != 3 or parts[0] != "quest_access":
        await query.answer(ok=False, error_message="Invalid purchase")
        return

    event_id = int(parts[1])
    user_id = int(parts[2])

    # Validate quest still exists and is for sale
    pricing = db_manager.get_quest_pricing(event_id)
    if not pricing or not pricing.is_active:
        await query.answer(ok=False, error_message="Quest no longer available")
        return

    # Check if user already has access
    if db_manager.user_has_quest_access(user_id, event_id):
        await query.answer(ok=False, error_message="You already own this quest")
        return

    # All checks passed
    await query.answer(ok=True)

async def successful_payment_callback(update: Update, context: CallbackContext):
    """Handle successful payment - grant access and create session."""
    payment = update.message.successful_payment
    user_id = update.effective_user.id

    # Parse payload
    parts = payment.invoice_payload.split(":")
    event_id = int(parts[1])

    # Record payment in database
    payment_record = db_manager.record_payment(
        user_id=user_id,
        event_id=event_id,
        amount_stars=payment.total_amount,
        telegram_payment_charge_id=payment.telegram_payment_charge_id,
        provider_payment_charge_id=payment.provider_payment_charge_id,
        status="completed"
    )

    # Grant quest access
    access = db_manager.grant_quest_access(
        user_id=user_id,
        event_id=event_id,
        access_type="purchased",
        payment_id=payment_record.id
    )

    # Get quest details
    quest = db_manager.get_event(event_id)

    # Send confirmation
    await update.message.reply_text(
        f"✅ **Payment Successful!**\n\n"
        f"You now have access to: **{quest.title}**\n\n"
        f"💡 To start playing:\n"
        f"1. Add this bot to your group chat\n"
        f"2. Send /start_quest {event_id}\n"
        f"3. Invite your team and begin!\n\n"
        f"Or tap the button below:",
        reply_markup=InlineKeyboardMarkup([[
            InlineKeyboardButton("🎮 Start Quest Now", callback_data=f"auto_start:{event_id}")
        ]]),
        parse_mode="Markdown"
    )

    # Log purchase for analytics
    logging.info(f"User {user_id} purchased quest {event_id} for {payment.total_amount} stars")
```

#### Task 2.2: Register Payment Handlers
**File:** `bot/telegram_bot.py`

```python
from telegram.ext import PreCheckoutQueryHandler, MessageHandler, filters

# Add to VilniusQuestsBot.setup_handlers():
app.add_handler(CommandHandler("set_price", setup_quest_pricing_command))
app.add_handler(CommandHandler("browse", browse_quests_command))
app.add_handler(CommandHandler("catalog", browse_quests_command))  # Alias

# Payment handlers
app.add_handler(PreCheckoutQueryHandler(precheckout_callback))
app.add_handler(MessageHandler(filters.SUCCESSFUL_PAYMENT, successful_payment_callback))
```

---

### Phase 3: Auto-Mod Session Creation (Week 3)

#### Task 3.1: Auto-Start Workflow
**File:** `bot/handlers/auto_mod.py`

```python
async def handle_auto_start_callback(update: Update, context: CallbackContext):
    """Handle auto-start button after purchase."""
    query = update.callback_query
    await query.answer()

    # Parse event_id
    event_id = int(query.data.split(":")[1])
    user_id = update.effective_user.id

    # Verify access
    if not db_manager.user_has_quest_access(user_id, event_id):
        await query.edit_message_text("❌ Access denied. Please purchase this quest first.")
        return

    # Ask for group chat selection
    await query.edit_message_text(
        "🎮 **Ready to start!**\n\n"
        "Choose where to play:\n"
        "1️⃣ Start in this private chat (solo mode)\n"
        "2️⃣ Add me to a group chat and use /start_quest there\n\n"
        "Which do you prefer?",
        reply_markup=InlineKeyboardMarkup([
            [InlineKeyboardButton("👤 Solo Mode", callback_data=f"solo_start:{event_id}")],
            [InlineKeyboardButton("👥 Group Mode", callback_data=f"group_instructions:{event_id}")]
        ])
    )

async def handle_solo_start(update: Update, context: CallbackContext):
    """Create session in private chat for solo play."""
    query = update.callback_query
    await query.answer()

    event_id = int(query.data.split(":")[1])
    user_id = update.effective_user.id
    chat_id = update.effective_chat.id

    # Verify access
    if not db_manager.user_has_quest_access(user_id, event_id):
        await query.edit_message_text("❌ Access denied")
        return

    # Check if active session exists
    existing_session = db_manager.get_active_session_for_chat(chat_id)
    if existing_session:
        await query.edit_message_text(
            "⚠️ You already have an active quest in this chat.\n"
            f"Use /session_status to check progress."
        )
        return

    # Create session automatically
    session = db_manager.create_session_from_event(
        event_id=event_id,
        chat_id=chat_id,
        name=f"Solo Quest - {user_id}",
        created_by=user_id
    )

    # Create team automatically
    team = db_manager.create_team(
        session_id=session.id,
        name=f"Player {user_id}",
        chat_id=chat_id
    )

    # Add user to team
    db_manager.add_team_member(team.id, user_id)

    # Start session immediately
    db_manager.start_session(session.id)

    # Track access usage
    db_manager.increment_quest_access_usage(user_id, event_id)

    # Send first stage
    quest = db_manager.get_event(event_id)
    stages = db_manager.get_stages(event_id)

    await query.edit_message_text(
        f"🎉 **Quest Started!**\n\n"
        f"📜 {quest.title}\n"
        f"📊 {len(stages)} stages ahead\n"
        f"💯 Goal: Complete all stages for maximum points!\n\n"
        f"Let's begin..."
    )

    # Send first stage after 2 seconds
    await asyncio.sleep(2)
    await send_stage_to_team(context.bot, session.id, team.id, 0)

async def handle_group_start_command(update: Update, context: CallbackContext):
    """Handle /start_quest <event_id> in group chats."""
    if update.effective_chat.type == "private":
        await update.message.reply_text("This command only works in group chats")
        return

    # Parse event_id
    if not context.args:
        await update.message.reply_text("Usage: /start_quest <quest_id>")
        return

    event_id = int(context.args[0])
    user_id = update.effective_user.id
    chat_id = update.effective_chat.id

    # Verify user has access
    if not db_manager.user_has_quest_access(user_id, event_id):
        quest = db_manager.get_event(event_id)
        pricing = db_manager.get_quest_pricing(event_id)

        if pricing:
            await update.message.reply_text(
                f"⛔ You don't have access to this quest.\n\n"
                f"💰 Purchase required: {pricing.price_stars} ⭐\n"
                f"Use /browse to see all available quests.",
                reply_markup=InlineKeyboardMarkup([[
                    InlineKeyboardButton("🛒 Buy Now", callback_data=f"buy_quest:{event_id}")
                ]])
            )
        else:
            await update.message.reply_text("❌ Quest not found or not available")

        return

    # Check if session already exists
    existing_session = db_manager.get_active_session_for_chat(chat_id)
    if existing_session:
        await update.message.reply_text(
            "⚠️ There's already an active quest in this group.\n"
            "Use /session_status to check progress or /session_end to finish it."
        )
        return

    # Auto-create session
    quest = db_manager.get_event(event_id)
    session = db_manager.create_session_from_event(
        event_id=event_id,
        chat_id=chat_id,
        name=f"{quest.title} - {update.effective_chat.title}",
        created_by=user_id
    )

    # Auto-create team and add creator
    team = db_manager.create_team(
        session_id=session.id,
        name=f"Team {update.effective_chat.title}",
        chat_id=chat_id
    )
    db_manager.add_team_member(team.id, user_id)

    # Start session
    db_manager.start_session(session.id)
    db_manager.increment_quest_access_usage(user_id, event_id)

    # Notify group
    await update.message.reply_text(
        f"🎉 **Quest Started!**\n\n"
        f"📜 {quest.title}\n"
        f"🎯 Created by: {update.effective_user.first_name}\n\n"
        f"👥 **Join the team:**\n"
        f"Type 'join' or /join to participate!\n\n"
        f"📊 Use /session_status to track progress\n"
        f"💡 Use /hint if you get stuck\n\n"
        f"Get ready for the first challenge..."
    )

    # Send first stage
    await asyncio.sleep(2)
    await send_stage_to_team(context.bot, session.id, team.id, 0)
```

---

### Phase 4: Database Manager Extensions (Week 3)

#### Task 4.1: Payment Operations
**File:** `bot/database/db_manager.py`

```python
def set_quest_pricing(self, event_id: int, price_stars: int, pricing_type: str,
                     subscription_duration_days: int = None) -> QuestPricing:
    """Set or update pricing for a quest."""
    with self.get_session() as session:
        # Check if pricing exists
        pricing = session.query(QuestPricing).filter_by(event_id=event_id).first()

        if pricing:
            # Update existing
            pricing.price_stars = price_stars
            pricing.pricing_type = pricing_type
            pricing.subscription_duration_days = subscription_duration_days
            pricing.updated_at = datetime.utcnow()
        else:
            # Create new
            pricing = QuestPricing(
                event_id=event_id,
                price_stars=price_stars,
                pricing_type=pricing_type,
                subscription_duration_days=subscription_duration_days
            )
            session.add(pricing)

        # Mark event as paid
        event = session.query(Event).get(event_id)
        event.is_paid = True

        session.commit()
        return pricing

def record_payment(self, user_id: int, event_id: int, amount_stars: int,
                  telegram_payment_charge_id: str, provider_payment_charge_id: str,
                  status: str = "completed") -> UserPayment:
    """Record a payment transaction."""
    with self.get_session() as session:
        payment = UserPayment(
            user_id=user_id,
            event_id=event_id,
            amount_stars=amount_stars,
            telegram_payment_charge_id=telegram_payment_charge_id,
            provider_payment_charge_id=provider_payment_charge_id,
            status=status,
            payment_method="telegram_stars"
        )

        if status == "completed":
            payment.access_granted_at = datetime.utcnow()

            # Calculate expiry for subscriptions
            pricing = session.query(QuestPricing).filter_by(event_id=event_id).first()
            if pricing and pricing.subscription_duration_days:
                payment.access_expires_at = (
                    datetime.utcnow() + timedelta(days=pricing.subscription_duration_days)
                )

        session.add(payment)
        session.commit()
        return payment

def grant_quest_access(self, user_id: int, event_id: int, access_type: str,
                      payment_id: int = None, granted_by: int = None) -> QuestAccess:
    """Grant quest access to a user."""
    with self.get_session() as session:
        # Check if access already exists
        access = session.query(QuestAccess).filter_by(
            user_id=user_id,
            event_id=event_id
        ).first()

        if access:
            # Update existing
            access.is_active = True
            access.access_type = access_type
            access.payment_id = payment_id
        else:
            # Create new
            access = QuestAccess(
                user_id=user_id,
                event_id=event_id,
                access_type=access_type,
                payment_id=payment_id,
                granted_by=granted_by
            )
            session.add(access)

        # Set expiry from payment if applicable
        if payment_id:
            payment = session.query(UserPayment).get(payment_id)
            if payment:
                access.expires_at = payment.access_expires_at

        session.commit()
        return access

def user_has_quest_access(self, user_id: int, event_id: int) -> bool:
    """Check if user has active access to a quest."""
    with self.get_session() as session:
        access = session.query(QuestAccess).filter_by(
            user_id=user_id,
            event_id=event_id,
            is_active=True
        ).first()

        if not access:
            return False

        # Check expiry
        if access.expires_at and access.expires_at < datetime.utcnow():
            access.is_active = False
            session.commit()
            return False

        return True

def increment_quest_access_usage(self, user_id: int, event_id: int):
    """Increment usage counter when session is created."""
    with self.get_session() as session:
        access = session.query(QuestAccess).filter_by(
            user_id=user_id,
            event_id=event_id
        ).first()

        if access:
            access.sessions_created += 1
            access.last_used_at = datetime.utcnow()
            session.commit()

def get_published_quests_with_pricing(self):
    """Get all published quests with their pricing info."""
    with self.get_session() as session:
        quests = session.query(Event).filter_by(status="published").all()

        # Attach pricing and stage count
        for quest in quests:
            quest.pricing = session.query(QuestPricing).filter_by(
                event_id=quest.id,
                is_active=True
            ).first()

            quest.stage_count = session.query(Stage).filter_by(
                event_id=quest.id
            ).count()

        return quests
```

---

### Phase 5: Testing & Validation (Week 4)

#### Task 5.1: Payment Flow Testing

**Manual Test Scenarios:**
1. Admin sets quest pricing → Verify database entry
2. Player views quest catalog → See prices correctly
3. Player purchases quest → Payment succeeds, access granted
4. Player starts quest without payment → Blocked with purchase prompt
5. Player starts quest after payment → Auto-session creation works
6. Player tries to buy quest twice → Prevented

#### Task 5.2: Auto-Start Testing

**Test Scenarios:**
1. Solo mode start → Private chat session created
2. Group mode start → Group session created, team auto-created
3. Multiple players join → All added to team automatically
4. Session without access → Blocked appropriately
5. Concurrent sessions → Isolation maintained

---

### Phase 6: Admin Features & Monitoring (Week 4)

#### Task 6.1: Revenue Dashboard
**File:** `bot/handlers/commands/admin_revenue.py`

```python
async def revenue_dashboard_command(update: Update, context: CallbackContext):
    """Show revenue analytics for admin."""
    user_id = update.effective_user.id

    if not check_admin_access(user_id):
        await update.message.reply_text("⛔ Admin access required")
        return

    # Get revenue stats
    stats = db_manager.get_revenue_stats()

    message = (
        "💰 **Revenue Dashboard**\n\n"
        f"**Total Revenue:** {stats['total_stars']} ⭐\n"
        f"**Total Purchases:** {stats['total_purchases']}\n"
        f"**Active Subscriptions:** {stats['active_subscriptions']}\n\n"
        f"**Top Selling Quests:**\n"
    )

    for quest in stats['top_quests'][:5]:
        message += f"  • {quest['title']}: {quest['purchases']} sales\n"

    message += f"\n**Recent Purchases:** {stats['purchases_24h']} (24h)"

    await update.message.reply_text(message, parse_mode="Markdown")

async def grant_access_command(update: Update, context: CallbackContext):
    """Admin: Grant free access to a user.

    Usage: /grant_access <user_id> <event_id>
    """
    user_id = update.effective_user.id

    if not check_admin_access(user_id):
        return

    if len(context.args) != 2:
        await update.message.reply_text("Usage: /grant_access <user_id> <event_id>")
        return

    target_user_id = int(context.args[0])
    event_id = int(context.args[1])

    # Grant access
    access = db_manager.grant_quest_access(
        user_id=target_user_id,
        event_id=event_id,
        access_type="admin_granted",
        granted_by=user_id
    )

    await update.message.reply_text(
        f"✅ Access granted to user {target_user_id} for quest {event_id}"
    )
```

---

## 📊 Success Metrics

### Business Metrics
- **Revenue per quest:** Target 1000+ ⭐ per month
- **Conversion rate:** 10-20% of catalog viewers purchase
- **Active subscriptions:** Track monthly recurring revenue
- **Refund rate:** < 5%

### Technical Metrics
- **Payment success rate:** > 95%
- **Auto-session creation:** 100% success rate
- **Access verification latency:** < 500ms
- **Payment webhook processing:** < 2 seconds

---

## 🔒 Security Considerations

1. **Verify payment charges** - Always validate `telegram_payment_charge_id`
2. **Prevent duplicate charges** - Check existing payments before processing
3. **Access expiry enforcement** - Background job to deactivate expired access
4. **Audit trail** - Log all payment and access grant actions
5. **Refund handling** - Implement webhook for refund events
6. **Rate limiting** - Prevent payment spam/abuse

---

## 📅 Implementation Timeline

| Week | Phase | Deliverables |
|------|-------|--------------|
| 1 | Database & Models | Tables created, models implemented, migrations run |
| 2 | Payment Handlers | Purchase flow working, invoice generation, payment confirmation |
| 3 | Auto-Mod System | Solo/group auto-start, access verification, session creation |
| 4 | Testing & Admin | Full flow tested, revenue dashboard, admin tools |

**Total Estimated Effort:** 4 weeks

---

## 🚀 Launch Checklist

- [ ] Database migrations run in production
- [ ] Payment handlers tested with real Telegram Stars
- [ ] Auto-session creation verified in multiple scenarios
- [ ] Revenue dashboard accessible to admins
- [ ] Refund policy documented
- [ ] Terms of service updated
- [ ] User documentation created
- [ ] Support channels ready for payment questions
- [ ] Monitoring/alerts configured for payment failures
- [ ] Backup payment records implementation

---

**Next Step:** Begin Phase 1 - Create database models and run migrations.
