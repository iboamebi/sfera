export interface InstrumentTypeApiDto {
  id: string;
  name: string;
  manufacturer: string | null;
  model: string | null;
  measurement_type: string | null;
  accuracy_class: string | null;
  verification_interval_months: number | null;
  description: string | null;
  battery_replacement_allowed: boolean;
  is_composite: boolean;
  description_type_number: string | null;
  description_type_version: string | null;
  description_type_date: string | null;
  description_type_url: string | null;
  archived: boolean;
}
