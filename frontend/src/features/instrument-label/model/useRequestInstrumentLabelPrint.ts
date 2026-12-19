import { useMutation } from "@tanstack/react-query";

import { requestInstrumentLabelPrint } from "../api/requestInstrumentLabelPrint";

export function useRequestInstrumentLabelPrint() {
  return useMutation({
    mutationFn: ({
      customerId,
      labelIds,
    }: {
      customerId: string;
      labelIds: string[];
    }) => requestInstrumentLabelPrint(customerId, labelIds),
  });
}
