
#include <cjson/cJSON.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define MAX_LINE 65536

int choose_move(int moves[][2], int count, int result[2]) {
  if (count == 0)
    return 0;

  // TODO: Implement your strategy here.
  int index = rand() % count;

  result[0] = moves[index][0];
  result[1] = moves[index][1];

  return 1;
}

int main(void) {
  char line[MAX_LINE];

  while (fgets(line, sizeof(line), stdin)) {
    cJSON *root = cJSON_Parse(line);

    if (!root)
      continue;

    cJSON *legal_moves = cJSON_GetObjectItem(root, "legal_moves");

    int moves[81][2];
    int count = 0;

    if (cJSON_IsArray(legal_moves)) {
      cJSON *item;

      cJSON_ArrayForEach(item, legal_moves) {
        if (count >= 81)
          break;

        if (!cJSON_IsArray(item) || cJSON_GetArraySize(item) != 2)
          continue;

        cJSON *a = cJSON_GetArrayItem(item, 0);
        cJSON *b = cJSON_GetArrayItem(item, 1);

        if (!cJSON_IsNumber(a) || !cJSON_IsNumber(b))
          continue;

        moves[count][0] = a->valueint;
        moves[count][1] = b->valueint;
        count++;
      }
    }

    int move[2];

    if (choose_move(moves, count, move)) {
      printf("{\"move\":[%d,%d]}\n", move[0], move[1]);
    } else {
      printf("{\"move\":[-1,-1]}\n");
    }

    fflush(stdout);
    cJSON_Delete(root);
  }

  return 0;
}
