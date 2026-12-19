import { http } from "../../../shared/api/http";
import { mapInstrumentType } from "./instrumentTypeMapper";
import type { InstrumentTypeRead } from "../model/types";
import type { InstrumentTypeApiDto } from "./types";

export interface UpdateInstrumentTypeInput {
  name: string;
  manufacturer: string | null;
  model: string | null;
  measurementType: string | null;
  accuracyClass: string | null;
  verificationIntervalMonths: number | null;
  description: string | null;
  batteryReplacementAllowed: boolean;
  isComposite: boolean;
  descriptionTypeNumber: string | null;
  descriptionTypeVersion: string | null;
  descriptionTypeDate: string | null;
  descriptionTypeUrl: string | null;
}

export async function updateInstrumentType(
  instrumentTypeId: string,
  data: UpdateInstrumentTypeInput,
): Promise<InstrumentTypeRead> {
  const response = await http.put<InstrumentTypeApiDto>(
    `/instrument-types/${instrumentTypeId}`,
    {
      name: data.name,
      manufacturer: data.manufacturer,
      model: data.model,
      measurement_type: data.measurementType,
      accuracy_class: data.accuracyClass,
      verification_interval_months: data.verificationIntervalMonths,
      description: data.description,
      battery_replacement_allowed: data.batteryReplacementAllowed,
      is_composite: data.isComposite,
      description_type_number: data.descriptionTypeNumber,
      description_type_version: data.descriptionTypeVersion,
      description_type_date: data.descriptionTypeDate,
      description_type_url: data.descriptionTypeUrl,
    },
  );

  return mapInstrumentType(response.data);
}
