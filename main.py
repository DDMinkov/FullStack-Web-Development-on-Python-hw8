from fastapi import FastAPI, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List
import crud, models, schemas, database

app = FastAPI(title="Contacts API")

@app.on_event("startup")
async def startup():
    async with database.engine.begin() as conn:
        await conn.run_sync(models.Base.metadata.create_all)

@app.post("/contacts/", response_model=schemas.ContactResponse)
async def create_contact(contact: schemas.ContactCreate, db: AsyncSession = Depends(database.get_db)):
    return await crud.create_contact(db, contact)

@app.get("/contacts/", response_model=List[schemas.ContactResponse])
async def read_contacts(
    name: str = Query(None), 
    last_name: str = Query(None), 
    email: str = Query(None), 
    db: AsyncSession = Depends(database.get_db)
):
    return await crud.get_contacts(db, name, last_name, email)

@app.get("/contacts/upcoming-birthdays", response_model=List[schemas.ContactResponse])
async def upcoming_birthdays(db: AsyncSession = Depends(database.get_db)):
    return await crud.get_upcoming_birthdays(db)

@app.get("/contacts/{contact_id}", response_model=schemas.ContactResponse)
async def read_contact(contact_id: int, db: AsyncSession = Depends(database.get_db)):
    db_contact = await crud.get_contact(db, contact_id)
    if db_contact is None:
        raise HTTPException(status_code=404, detail="Contact not found")
    return db_contact

@app.put("/contacts/{contact_id}", response_model=schemas.ContactResponse)
async def update_contact(contact_id: int, contact: schemas.ContactUpdate, db: AsyncSession = Depends(database.get_db)):
    return await crud.update_contact(db, contact_id, contact)

@app.delete("/contacts/{contact_id}")
async def delete_contact(contact_id: int, db: AsyncSession = Depends(database.get_db)):
    success = await crud.delete_contact(db, contact_id)
    if not success:
        raise HTTPException(status_code=404, detail="Contact not found")
    return {"message": "Contact deleted successfully"}