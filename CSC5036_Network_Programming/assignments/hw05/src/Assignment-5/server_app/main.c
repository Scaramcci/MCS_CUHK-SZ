#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdbool.h>
#include <limits.h>
#include <math.h>

#include "../rpc_lib/c/include/cJSON.h"
#include "../rpc_lib/c/include/rpc_server_stub.h"
#include "functions.h"

// ============================================================================
// Helper utilities
// ============================================================================

/* Reject nonintegral and out-of-range values before conversion to C integers. */
bool parse_int32(cJSON *json, int32_t *out) {
    if (!cJSON_IsNumber(json) || !(json->valuedouble >= INT32_MIN &&
                                 json->valuedouble <= INT32_MAX)) return false;
    int32_t value = (int32_t)json->valuedouble;
    if ((double)value != json->valuedouble) return false;
    *out = value;
    return true;
}

bool parse_double(cJSON *json, double *out) {
    if (!cJSON_IsNumber(json) || !isfinite(json->valuedouble)) return false;
    *out = json->valuedouble;
    return true;
}

static bool arity(cJSON *args, int count) {
    return cJSON_IsArray(args) && cJSON_GetArraySize(args) == count;
}

/* The returned C string belongs to the caller, while cJSON copies its contents. */
static cJSON *string_result(char *value) {
    if (!value) return NULL;
    cJSON *result = cJSON_CreateString(value);
    free(value);
    return result;
}

cJSON *handle_add(cJSON *args) {
    int32_t a, b;
    if (!arity(args, 2) || !parse_int32(cJSON_GetArrayItem(args, 0), &a) ||
        !parse_int32(cJSON_GetArrayItem(args, 1), &b)) return NULL;
    int64_t sum = (int64_t)a + b;
    if (sum < INT32_MIN || sum > INT32_MAX) return NULL;
    return cJSON_CreateNumber(add_impl(a, b));
}

cJSON *handle_greet(cJSON *args) {
    cJSON *name = cJSON_GetArrayItem(args, 0);
    if (!arity(args, 1) || !cJSON_IsString(name)) return NULL;
    return string_result(greet_impl(name->valuestring));
}

cJSON *handle_is_positive(cJSON *args) {
    double value;
    if (!arity(args, 1) || !parse_double(cJSON_GetArrayItem(args, 0), &value)) return NULL;
    /* Preserve the sign even outside float's finite/normal range. */
    return cJSON_CreateBool(is_positive_impl(value > 0 ? 1.0f : value < 0 ? -1.0f : 0.0f));
}

cJSON *handle_echo(cJSON *args) {
    if (!arity(args, 1)) return NULL;
    return cJSON_Duplicate(cJSON_GetArrayItem(args, 0), 1);
}

cJSON *handle_no_return(cJSON *args) {
    if (!arity(args, 0)) return NULL;
    no_return_impl();
    return cJSON_CreateNull();
}

cJSON *handle_divide(cJSON *args) {
    int32_t a, b;
    if (!arity(args, 2) || !parse_int32(cJSON_GetArrayItem(args, 0), &a) ||
        !parse_int32(cJSON_GetArrayItem(args, 1), &b) || b == 0 ||
        (a == INT32_MIN && b == -1)) return NULL;
    bool error = false;
    int32_t value = divide_impl(a, b, &error);
    return error ? NULL : cJSON_CreateNumber(value);
}

cJSON *handle_sum_array(cJSON *args) {
    cJSON *array = cJSON_GetArrayItem(args, 0);
    if (!arity(args, 1) || !cJSON_IsArray(array)) return NULL;
    int count = cJSON_GetArraySize(array);
    int32_t *values = malloc((count ? (size_t)count : 1) * sizeof(*values));
    if (!values) return NULL;
    int index = 0;
    int64_t sum = 0;
    cJSON *item;
    cJSON_ArrayForEach(item, array) {
        if (!parse_int32(item, &values[index])) { free(values); return NULL; }
        sum += values[index++];
        /* Every prefix must fit: the provided implementation sums in int32. */
        if (sum < INT32_MIN || sum > INT32_MAX) { free(values); return NULL; }
    }
    cJSON *result = cJSON_CreateNumber(sum_array_impl(values, count));
    free(values);
    return result;
}

cJSON *handle_process_person(cJSON *args) {
    cJSON *object = cJSON_GetArrayItem(args, 0);
    if (!arity(args, 1) || !cJSON_IsObject(object)) return NULL;
    cJSON *name = cJSON_GetObjectItemCaseSensitive(object, "name");
    cJSON *age = cJSON_GetObjectItemCaseSensitive(object, "age");
    cJSON *student = cJSON_GetObjectItemCaseSensitive(object, "is_student");
    struct Person person;
    if (!cJSON_IsString(name) || !parse_int32(age, &person.age) ||
        !cJSON_IsBool(student)) return NULL;
    person.name = name->valuestring;
    person.is_student = cJSON_IsTrue(student);
    return string_result(process_person_impl(&person));
}

cJSON *handle_get_greetings(cJSON *args) {
    cJSON *array = cJSON_GetArrayItem(args, 0);
    if (!arity(args, 1) || !cJSON_IsArray(array)) return NULL;
    int count = cJSON_GetArraySize(array);
    cJSON *result = cJSON_CreateArray();
    if (!result || count == 0) return result;
    char **names = malloc((size_t)count * sizeof(*names));
    if (!names) { cJSON_Delete(result); return NULL; }
    int index = 0;
    cJSON *item;
    cJSON_ArrayForEach(item, array) {
        if (!cJSON_IsString(item)) { free(names); cJSON_Delete(result); return NULL; }
        names[index++] = item->valuestring;
    }
    char **greetings = get_greetings_impl(names, count);
    free(names);
    if (!greetings) { cJSON_Delete(result); return NULL; }
    bool ok = true;
    for (int i = 0; i < count; ++i) {
        cJSON *greeting = string_result(greetings[i]);
        if (!greeting || !cJSON_AddItemToArray(result, greeting)) {
            cJSON_Delete(greeting);
            ok = false;
        }
    }
    free(greetings);
    if (!ok) { cJSON_Delete(result); return NULL; }
    return result;
}

int main(int argc, char *argv[]) {
    if (argc != 2) {
        fprintf(stderr, "Usage: server <port>\n");
        return 1;
    }

    int port = atoi(argv[1]);
    if (port <= 0 || port > 65535) {
        fprintf(stderr, "Invalid port number: %s\n", argv[1]);
        return 1;
    }

    rpc_server_t *server = rpc_server_create(port);
    if (!server) {
        fprintf(stderr, "Failed to create RPC server on port %d\n", port);
        return 1;
    }

    // Register all RPC handlers
    rpc_server_register_function(server, "add", handle_add);
    rpc_server_register_function(server, "greet", handle_greet);
    rpc_server_register_function(server, "is_positive", handle_is_positive);
    rpc_server_register_function(server, "echo", handle_echo);
    rpc_server_register_function(server, "no_return", handle_no_return);
    rpc_server_register_function(server, "divide", handle_divide);
    rpc_server_register_function(server, "sum_array", handle_sum_array);
    rpc_server_register_function(server, "process_person", handle_process_person);
    rpc_server_register_function(server, "get_greetings", handle_get_greetings);

    // Start server (blocking call)
    rpc_server_start(server);
    
    // Cleanup (reached only if server stops gracefully)
    rpc_server_destroy(server);
    free(server);
    printf("Server exiting.\n");
    return 0;
}

