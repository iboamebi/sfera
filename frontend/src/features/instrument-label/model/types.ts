export type InstrumentLabelStatus =
  | "AVAILABLE"
  | "BOUND"
  | "REPLACED"
  | "VOIDED";

export type InstrumentLabelType = "QR" | "BARCODE" | "DATAMATRIX";

export interface InstrumentLabelRead {
  id: string;
  labelType: InstrumentLabelType;
  value: string;
  status: InstrumentLabelStatus;
  instrumentId: string | null;
}
