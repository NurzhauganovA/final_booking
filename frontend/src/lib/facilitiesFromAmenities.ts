import type { IconType } from 'react-icons';
import {
  FaBath,
  FaBell,
  FaBriefcase,
  FaCheck,
  FaCoffee,
  FaCocktail,
  FaDog,
  FaDumbbell,
  FaHotdog,
  FaParking,
  FaPlug,
  FaShuttleVan,
  FaSmokingBan,
  FaSnowflake,
  FaSpa,
  FaSwimmingPool,
  FaUtensils,
  FaWifi,
} from 'react-icons/fa';
import type { Facility } from '@/types';

const RULES: { test: (s: string) => boolean; icon: IconType }[] = [
  { test: (s) => /wi-?fi|internet/i.test(s), icon: FaWifi },
  { test: (s) => /pool|swimming/i.test(s), icon: FaSwimmingPool },
  { test: (s) => /spa|wellness|sauna/i.test(s), icon: FaSpa },
  { test: (s) => /park(ing)?|car /i.test(s), icon: FaParking },
  { test: (s) => /gym|fitness/i.test(s), icon: FaDumbbell },
  { test: (s) => /breakfast|buffet|restaurant|dining|food/i.test(s), icon: FaUtensils },
  { test: (s) => /coffee/i.test(s), icon: FaCoffee },
  { test: (s) => /bar|drink|cocktail/i.test(s), icon: FaCocktail },
  { test: (s) => /air|climate|cooling/i.test(s), icon: FaSnowflake },
  { test: (s) => /shuttle|airport/i.test(s), icon: FaShuttleVan },
  { test: (s) => /ev|charging|electric/i.test(s), icon: FaPlug },
  { test: (s) => /laundry|wash/i.test(s), icon: FaBath },
  { test: (s) => /pet|dog/i.test(s), icon: FaDog },
  { test: (s) => /smok|non-smok/i.test(s), icon: FaSmokingBan },
  { test: (s) => /24|front desk|concierge|service/i.test(s), icon: FaBell },
  { test: (s) => /meeting|business/i.test(s), icon: FaBriefcase },
  { test: (s) => /snack|hotdog|kids/i.test(s), icon: FaHotdog },
];

/** Map amenity labels from the API to icon+name rows for the template UI. */
export function facilitiesFromAmenityNames(names: string[]): Facility[] {
  return names.map((name) => {
    const lower = name.toLowerCase();
    const icon = RULES.find((r) => r.test(lower))?.icon ?? FaCheck;
    return { name, icon };
  });
}
