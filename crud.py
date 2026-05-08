from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import or_, extract
from datetime import date, timedelta
from typing import Optional, List
import models, schemas

async def get_contacts(
    db: AsyncSession, 
    name: Optional[str] = None, 
    last_name: Optional[str] = None, 
    email: Optional[str] = None
) -> List[models.Contact]:
    query = select(models.Contact)
    if name:
        query = query.filter(models.Contact.first_name.ilike(f"%{name}%"))
    if last_name:
        query = query.filter(models.Contact.last_name.ilike(f"%{last_name}%"))
    if email:
        query = query.filter(models.Contact.email.ilike(f"%{email}%"))
    
    result = await db.execute(query)
    return list(result.scalars().all())

async def get_contact(db: AsyncSession, contact_id: int) -> Optional[models.Contact]:
    result = await db.execute(select(models.Contact).filter(models.Contact.id == contact_id))
    return result.scalar_one_or_none()

async def create_contact(db: AsyncSession, contact: schemas.ContactCreate) -> models.Contact:
    db_contact = models.Contact(**contact.model_dump())
    db.add(db_contact)
    await db.commit()
    await db.refresh(db_contact)
    return db_contact

async def update_contact(db: AsyncSession, contact_id: int, contact_data: schemas.ContactUpdate) -> Optional[models.Contact]:
    db_contact = await get_contact(db, contact_id)
    if db_contact:
        for key, value in contact_data.model_dump().items():
            setattr(db_contact, key, value)
        await db.commit()
        await db.refresh(db_contact)
    return db_contact

async def delete_contact(db: AsyncSession, contact_id: int) -> Optional[models.Contact]:
    db_contact = await get_contact(db, contact_id)
    if db_contact:
        await db.delete(db_contact)
        await db.commit()
        return db_contact
    return None

async def get_upcoming_birthdays(db: AsyncSession) -> List[models.Contact]:
    today = date.today()
    days_7 = today + timedelta(days=7)
    
    query = select(models.Contact).filter(
        or_(
            extract('month', models.Contact.birthday) == today.month,
            extract('month', models.Contact.birthday) == days_7.month
        )
    )
    result = await db.execute(query)
    contacts = result.scalars().all()
    
    upcoming = []
    for c in contacts:
        try:
            bday_this_year = c.birthday.replace(year=today.year)
        except ValueError: # Для 29 лютого
            bday_this_year = c.birthday.replace(year=today.year, month=2, day=28)
            
        if today <= bday_this_year <= days_7:
            upcoming.append(c)
    return upcoming