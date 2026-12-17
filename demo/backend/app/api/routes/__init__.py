from fastapi import APIRouter

from app.api.routes import (
    auth, departments, faculty, rooms, laboratories, equipment, 
    courses, batches, schedules, simulations, approvals, notifications, 
    audit, jobs, students, bookings, timetables
)

router = APIRouter()

router.include_router(auth.router, prefix="/auth", tags=["auth"])
router.include_router(departments.router, prefix="/departments", tags=["departments"])
router.include_router(faculty.router, prefix="/faculty", tags=["faculty"])
router.include_router(rooms.router, prefix="/rooms", tags=["rooms"])
router.include_router(laboratories.router, prefix="/laboratories", tags=["laboratories"])
router.include_router(equipment.router, prefix="/equipment", tags=["equipment"])
router.include_router(courses.router, prefix="/courses", tags=["courses"])
router.include_router(batches.router, prefix="/batches", tags=["batches"])
router.include_router(schedules.router, prefix="/schedules", tags=["schedules"])
router.include_router(simulations.router, prefix="/simulations", tags=["simulations"])
router.include_router(approvals.router, prefix="/approvals", tags=["approvals"])
router.include_router(notifications.router, prefix="/notifications", tags=["notifications"])
router.include_router(audit.router, prefix="/audit", tags=["audit"])
router.include_router(jobs.router, prefix="/jobs", tags=["jobs"])
router.include_router(students.router, prefix="/students", tags=["students"])
router.include_router(bookings.router, prefix="/bookings", tags=["bookings"])
router.include_router(timetables.router, prefix="/timetables", tags=["timetables"])
