#!/usr/bin/env python3
"""
Test script to check and update expired danger zones in the database
Run this from the project root: python test_zone_expiry.py
"""

import sys
from datetime import datetime, timedelta
from backend.models.db_schema import db
from backend.models.reported_zone import ReportedDangerZone
from backend.services.danger_zone_service import mark_expired_zones_invisible
from backend.app import create_app

def test_zone_visibility():
    """Test and fix expired zones"""
    app = create_app()
    
    with app.app_context():
        print("\n" + "="*60)
        print("🔍 CHECKING DANGER ZONES IN DATABASE")
        print("="*60 + "\n")
        
        # Get all zones
        all_zones = ReportedDangerZone.query.all()
        
        if not all_zones:
            print("❌ No danger zones found in database")
            return
        
        print(f"📊 Total zones in DB: {len(all_zones)}\n")
        
        current_time = datetime.utcnow()
        print(f"⏰ Current UTC Time: {current_time.isoformat()}\n")
        
        # Display each zone
        for i, zone in enumerate(all_zones, 1):
            print(f"Zone {i}:")
            print(f"  ID: {zone.id}")
            print(f"  Service: {zone.service_id}")
            print(f"  Type: {zone.risk_type}")
            print(f"  Location: ({zone.latitude}, {zone.longitude})")
            print(f"  Radius: {zone.radius}m")
            print(f"  Approved: {zone.approved}")
            print(f"  Until: {zone.until.isoformat() if zone.until else 'NULL (permanent)'}")
            print(f"  Visibility (DB): {zone.visibility}")
            
            if zone.until:
                is_expired = current_time > zone.until
                time_diff = zone.until - current_time
                print(f"  Status: {'❌ EXPIRED' if is_expired else '✅ ACTIVE'}")
                if is_expired:
                    print(f"  Expired: {abs(time_diff)} ago")
                else:
                    print(f"  Expires in: {time_diff}")
            else:
                print(f"  Status: ✅ PERMANENT (no expiry)")
            
            is_visible_runtime = zone.is_currently_visible()
            print(f"  Visibility (runtime): {is_visible_runtime}")
            print()
        
        # Now mark expired zones as invisible
        print("="*60)
        print("🔧 UPDATING EXPIRED ZONES")
        print("="*60 + "\n")
        
        updated_count = mark_expired_zones_invisible()
        
        if updated_count > 0:
            print(f"\n✅ Updated {updated_count} zone(s)")
            
            # Re-fetch and display
            print("\n" + "="*60)
            print("📊 UPDATED DATABASE STATE")
            print("="*60 + "\n")
            
            all_zones = ReportedDangerZone.query.all()
            for i, zone in enumerate(all_zones, 1):
                if zone.until and current_time > zone.until:
                    print(f"Zone {i} (ID: {zone.id}):")
                    print(f"  Until: {zone.until.isoformat()}")
                    print(f"  Visibility (DB): {zone.visibility} {'✅ CORRECT' if not zone.visibility else '❌ WRONG'}")
                    print()
        else:
            print("✅ No expired zones found - database is up to date")
        
        print("="*60 + "\n")

if __name__ == "__main__":
    try:
        test_zone_visibility()
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
