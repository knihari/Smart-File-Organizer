#include<stdio.h>
int main()
{

	int n;
	int key,found=0,i=0;
	int low=0,high=n-1,mid;
	printf("enter no. of elements in an array:");
	scanf("%d",&n);
	int array[n];	
	printf("enter the array elements:");
	for(i=0;i<n;i++)
	{
		scanf("%d",&array[i]);
	}
	printf("enter key value to search:");
	scanf("%d",&key);
	while(low<=high){
		mid=(low+high)/2;
		if(array[mid]==key)
		{
			printf("key found at index %d",mid);
			found=1;
			break;
		}else if(array[mid]<key)
		{
			low=mid+1;
		}else
		{
			high=mid-1;
		}
	}
	if(found==0)
	{
		printf("key not found");
	}
	return 0;
	
}
