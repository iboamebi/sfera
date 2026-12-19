export interface InstrumentTypeRead {
  id: string;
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
  archived: boolean;
}
