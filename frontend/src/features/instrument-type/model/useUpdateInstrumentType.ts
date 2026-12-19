import { useMutation, useQueryClient } from "@tanstack/react-query";

import {
  updateInstrumentType,
  type UpdateInstrumentTypeInput,
} from "../api/updateInstrumentType";

export function useUpdateInstrumentType(instrumentTypeId: string) {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (data: UpdateInstrumentTypeInput) =>
      updateInstrumentType(instrumentTypeId, data),
    onSuccess: async (data) => {
      queryClient.setQueryData(["instrument-types", instrumentTypeId], data);
      await queryClient.invalidateQueries({ queryKey: ["instrument-types"] });
    },
  });
}
