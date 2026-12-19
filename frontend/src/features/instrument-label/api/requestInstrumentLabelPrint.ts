import { http } from "../../../shared/api/http";
import type { InstrumentLabelApiDto } from "./types";

export async function requestInstrumentLabelPrint(
  customerId: string,
  labelIds: string[],
): Promise<void> {
  await http.post<InstrumentLabelApiDto[]>(
    "/instrument-labels/print-request",
    {
      customer_id: customerId,
      label_ids: labelIds,
    },
  );
}
