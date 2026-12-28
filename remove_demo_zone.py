#!/usr/bin/env python3
"""
Script to remove demo danger zone from database
"""

import sys
from backend.models.db_schema import db
from backend.models.reported_zone import ReportedDangerZone
from backend.app import create_app

def remove_demo_zone():
    """Remove demo zone with ID 19"""
    app = create_app()
    
    with app.app_context():
        print("\n" + "="*60)
        print("🗑️  REMOVING DEMO ZONE")
        print("="*60 + "\n")
        
        # Find the demo zone (ID 19)
        zone = ReportedDangerZone.query.get(19)
        
        if not zone:
            print("❌ Zone ID 19 not found in database")
            return False
        
        print(f"Found zone to delete:")
        print(f"  ID: {zone.id}")
        print(f"  Service: {zone.service_id}")
        print(f"  Type: {zone.risk_type}")
        print(f"  Until: {zone.until.isoformat() if zone.until else 'NULL'}")
        print(f"  Visibility: {zone.visibility}\n")
        
        # Delete the zone
        db.session.delete(zone)
        db.session.commit()
        
        print(f"✅ Zone {zone.id} deleted successfully from database\n")
        
        # Verify deletion
        verify_zone = ReportedDangerZone.query.get(19)
        if verify_zone is None:
            print("✅ Verified: Zone 19 no longer exists in database")
            return True
        else:
            print("❌ Error: Zone 19 still exists!")
            return False

def display_remaining_zones():
    """Display all remaining zones"""
    app = create_app()
    
    with app.app_context():
        print("\n" + "="*60)
        print("📊 REMAINING ZONES IN DATABASE")
        print("="*60 + "\n")
        
        zones = ReportedDangerZone.query.all()
        print(f"Total zones: {len(zones)}\n")
        
        for zone in zones:
            print(f"Zone {zone.id}: {zone.risk_type} (Service: {zone.service_id}, Approved: {zone.approved})")
        
        print()

if __name__ == "__main__":
    try:
        success = remove_demo_zone()
        display_remaining_zones()
        
        if success:
            print("🎉 Demo data cleanup completed successfully!")
            sys.exit(0)
        else:
            print("❌ Failed to remove demo zone")
            sys.exit(1)
            
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
