#!/usr/bin/env python3
"""
Script to create a demo danger zone with past expiry time and test auto-visibility update
"""

import sys
from datetime import datetime, timedelta
from backend.models.db_schema import db
from backend.models.reported_zone import ReportedDangerZone
from backend.services.danger_zone_service import mark_expired_zones_invisible
from backend.app import create_app

def create_demo_zone():
    """Create a new demo zone with expired time"""
    app = create_app()
    
    with app.app_context():
        print("\n" + "="*60)
        print("✨ CREATING DEMO DANGER ZONE")
        print("="*60 + "\n")
        
        # Demo zone data (similar to existing zones in DB)
        demo_zone = ReportedDangerZone(
            service_id=99,  # Demo service ID
            latitude=19.5844,  # Pune city center
            longitude=74.3045,
            radius=750,  # 750 meters
            risk_type="ACCIDENT_ZONE",
            approved=True,  # Make it approved so it's visible to tourists
            created_at=datetime.utcnow(),
            until=datetime.utcnow() - timedelta(minutes=5),  # Expired 5 minutes ago
            visibility=True  # Initially set to True (should auto-update to False)
        )
        
        db.session.add(demo_zone)
        db.session.commit()
        
        print(f"✅ Created Zone:")
        print(f"  ID: {demo_zone.id}")
        print(f"  Service: {demo_zone.service_id}")
        print(f"  Type: {demo_zone.risk_type}")
        print(f"  Location: ({demo_zone.latitude}, {demo_zone.longitude})")
        print(f"  Radius: {demo_zone.radius}m")
        print(f"  Approved: {demo_zone.approved}")
        print(f"  Until: {demo_zone.until.isoformat()}")
        print(f"  Visibility (DB - BEFORE UPDATE): {demo_zone.visibility}")
        print(f"\n⏰ Current UTC Time: {datetime.utcnow().isoformat()}")
        print(f"⚠️  Zone expired {(datetime.utcnow() - demo_zone.until).total_seconds() / 60:.1f} minutes ago\n")
        
        return demo_zone.id

def test_auto_update(zone_id):
    """Test if the auto-update function marks the zone as invisible"""
    app = create_app()
    
    with app.app_context():
        print("="*60)
        print("🧪 TESTING AUTO-UPDATE FUNCTION")
        print("="*60 + "\n")
        
        # Get the zone BEFORE update
        zone_before = ReportedDangerZone.query.get(zone_id)
        print(f"Before update:")
        print(f"  Visibility (DB): {zone_before.visibility}")
        print(f"  is_currently_visible(): {zone_before.is_currently_visible()}\n")
        
        # Run the auto-update function
        print("Running mark_expired_zones_invisible()...\n")
        updated_count = mark_expired_zones_invisible()
        
        # Get the zone AFTER update
        zone_after = ReportedDangerZone.query.get(zone_id)
        print(f"After update:")
        print(f"  Updated zones count: {updated_count}")
        print(f"  Visibility (DB): {zone_after.visibility}")
        print(f"  is_currently_visible(): {zone_after.is_currently_visible()}\n")
        
        # Verify
        print("="*60)
        if zone_after.visibility is False:
            print("✅ SUCCESS! Zone visibility correctly updated to False")
        else:
            print("❌ FAILED! Zone visibility is still True")
        print("="*60 + "\n")
        
        return zone_after.visibility is False

def display_all_zones():
    """Display all zones in database"""
    app = create_app()
    
    with app.app_context():
        print("="*60)
        print("📊 ALL ZONES IN DATABASE")
        print("="*60 + "\n")
        
        zones = ReportedDangerZone.query.all()
        current_time = datetime.utcnow()
        
        for zone in zones:
            status = "✅ ACTIVE" if (zone.until is None or current_time <= zone.until) else "❌ EXPIRED"
            visibility_status = "✅ VISIBLE" if zone.visibility else "❌ HIDDEN"
            
            print(f"Zone {zone.id}:")
            print(f"  Service: {zone.service_id} | Type: {zone.risk_type} | Approved: {zone.approved}")
            print(f"  Until: {zone.until.isoformat() if zone.until else 'NULL (permanent)'}")
            print(f"  DB Visibility: {visibility_status}")
            print(f"  Time Status: {status}")
            print()

if __name__ == "__main__":
    try:
        # Step 1: Create demo zone
        zone_id = create_demo_zone()
        
        # Step 2: Display all zones
        display_all_zones()
        
        # Step 3: Test auto-update
        success = test_auto_update(zone_id)
        
        # Step 4: Display all zones again
        display_all_zones()
        
        if success:
            print("🎉 All tests passed! Auto-update is working correctly.")
            sys.exit(0)
        else:
            print("❌ Test failed!")
            sys.exit(1)
            
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
